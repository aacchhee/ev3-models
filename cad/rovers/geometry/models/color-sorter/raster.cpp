// Orthographic triangle raster for the shared guide renderer. LDraw units, +Z towards the eye.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
struct Face {
    float x, y, z, colour[3];
    int part;
    bool placed, light;
};
struct Pixel {
    float z = -1e8;
    int id = -1;
};
}
extern "C" void render(int w, int h, int ss, int count, double x0, double y0, double scale,
                       const double* triangles, const int* parts, const uint8_t* placed,
                       const uint8_t* colours, const uint8_t* light, uint8_t* output,
                       uint8_t* visible, float* depth, uint8_t* added) {
    int width=w*ss, height=h*ss;
    std::vector<Pixel> pix(width*height);
    std::vector<Face> faces(count);
    for(int i=0; i<count; ++i) {
        auto p=triangles+i*9;
        double ax=p[3]-p[0], ay=p[4]-p[1], az=p[5]-p[2];
        double bx=p[6]-p[0], by=p[7]-p[1], bz=p[8]-p[2];
        double nx=ay*bz-az*by, ny=az*bx-ax*bz, nz=ax*by-ay*bx;
        if(std::abs(nz)<1.e-10) continue;
        double norm=std::copysign(std::sqrt(nx*nx+ny*ny+nz*nz),nz);
        auto& f=faces[i];
        f.x=nx/norm; f.y=ny/norm; f.z=nz/norm;
        f.part=parts[i]; f.placed=placed[f.part]; f.light=light[i]&&!f.placed;
        double lamp=(-.45*f.x-.82*f.y+.65*f.z)/std::sqrt(.45*.45+.82*.82+.65*.65);
        double lit=.74+.30*std::max(0.,lamp)+.11*f.z-.085*f.y-.055*f.x;
        double mean=0;
        for(int c=0; c<3; ++c) {
            f.colour[c]=std::min(250.,colours[i*3+c]*lit);
            mean+=f.colour[c]/3;
        }
        if(f.placed) for(int c=0; c<3; ++c) f.colour[c]=.33*mean+156+7.5*c;
        double s=scale*ss;
        int left=std::max(0,(int)((std::min({p[0],p[3],p[6]})-x0)*s));
        int right=std::min(width-1,(int)((std::max({p[0],p[3],p[6]})-x0)*s));
        int top=std::max(0,(int)((std::min({p[1],p[4],p[7]})-y0)*s));
        int bottom=std::min(height-1,(int)((std::max({p[1],p[4],p[7]})-y0)*s));
        for(int y=top;y<=bottom;++y) {
            double dy=(y+.5)/s+y0-p[1];
            for(int x=left;x<=right;++x) {
                double dx=(x+.5)/s+x0-p[0];
                double u=(dx*by-dy*bx)/nz, v=(dy*ax-dx*ay)/nz;
                if(u < -1e-7 || v < -1e-7 || u+v>1.0000001) continue;
                auto& q=pix[y*width+x];
                double z=p[2]+az*u+bz*v;
                if(z>q.z) { q.z=z; q.id=i; }
            }
        }
    }
    const float grey[3]={112,124,136}, dark[3]={38,50,60}, pale[3]={125,138,150};
    const int radius=std::max(2,(int)std::round(1.6*ss));
    std::vector<uint8_t> ink(width*height);
    for(int y=0;y<height;++y) for(int x=0;x<width;++x) {
        int j=y*width+x;
        auto q=pix[j];
        if(q.id<0) continue;
        visible[j]=1;
        auto& f=faces[q.id];
        if(!f.light) continue;
        bool edge=false;
        for(int off:{1,-1,width,-width}) {
            int i=j+off;
            if(i>=0 && i<width*height && (pix[i].id<0 || faces[pix[i].id].part!=f.part)) edge=true;
        }
        if(!edge) continue;
        for(int dy=-radius; dy<=radius; ++dy) for(int dx=-radius;dx<=radius;++dx) {
            if(dx*dx+dy*dy>radius*radius || x+dx<0 || x+dx>=width || y+dy<0 || y+dy>=height) continue;
            int i=j+dy*width+dx;
            if(pix[i].z<q.z+1 && (pix[i].id<0 || faces[pix[i].id].part!=f.part)) ink[i]=1;
        }
    }
    for(int y=0;y<h;++y) for(int x=0;x<w;++x) {
        float rgb[3]={};
        int k=y*w+x;
        for(int dy=0;dy<ss;++dy) for(int dx=0;dx<ss;++dx) {
            int j=(y*ss+dy)*width+x*ss+dx;
            auto q=pix[j];
            if(dx==0 && dy==0) { depth[k]=q.z; added[k]=q.id>=0&&!faces[q.id].placed; }
            if(ink[j] || q.id<0) {
                for(int c=0;c<3;++c) rgb[c]+=ink[j]?dark[c]:255;
                continue;
            }
            auto& f=faces[q.id];
            float edge=0;
            for(int off:{1,-1,width,-width}) {
                int i=j+off;
                if(i<0 || i>=width*height || pix[i].id<0 || pix[i].z<q.z-3) edge=.8;
                else {
                    auto& b=faces[pix[i].id];
                    if(b.part!=f.part) edge=std::max(edge,.55f);
                    if(std::abs(q.z-pix[i].z)<3 && std::abs(f.x*b.x+f.y*b.y+f.z*b.z)<.72f)
                        edge=std::max(edge,.42f);
                }
            }
            auto pen=f.placed?grey:(f.colour[0]+f.colour[1]+f.colour[2]<225?pale:dark);
            for(int c=0;c<3;++c) rgb[c]+=f.colour[c]*(1-edge)+pen[c]*edge;
        }
        for(int c=0;c<3;++c) output[k*3+c]=std::min(255.f,rgb[c]/(ss*ss));
    }
}

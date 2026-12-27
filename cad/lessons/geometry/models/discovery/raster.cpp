// CPU depth buffer for the Discovery plates. The palette and all projected
// points, outlines, shaft profiles, arrows and socket marks use LDraw units.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
struct Pixel {
    float z = -1e9, nx{}, ny{}, nz{};
    unsigned char rgb[3]{};
    bool light = false, fresh = false;
    int part = -1;
};
}

extern "C" void render(int w, int h, int ss, double x0, double y0, double scale,
                       int count, const double *points, const int *data,
                       const double *palette, unsigned char *out,
                       float *depth, bool *fresh, bool *mask) {
    int W = w * ss, H = h * ss;
    std::vector<Pixel> buffer(W * H);
    for (int i = 0; i < count; ++i, points += 9, data += 3) {
        const auto p = points;
        const double dx = p[3]-p[0], dy = p[4]-p[1], dz = p[5]-p[2];
        const double ex = p[6]-p[0], ey = p[7]-p[1], ez = p[8]-p[2];
        const double area = dx*ey - dy*ex;
        if (std::abs(area) < 1e-9) continue;
        double x = (p[0]-x0)*scale*ss-.5, y = (p[1]-y0)*scale*ss-.5;
        int a = std::max(0,int(std::ceil(x+std::min({0.,dx,ex})*scale*ss)));
        int b = std::min(W-1,int(std::floor(x+std::max({0.,dx,ex})*scale*ss)));
        int c = std::max(0,int(std::ceil(y+std::min({0.,dy,ey})*scale*ss)));
        int d = std::min(H-1,int(std::floor(y+std::max({0.,dy,ey})*scale*ss)));
        if (a>b || c>d) continue;
        const double f = 1./(scale*ss*area);
        Pixel ink;
        const double nx = dy*ez-dz*ey, ny = dz*ex-dx*ez;
        const double r = std::copysign(1/std::sqrt(nx*nx+ny*ny+area*area),area);
        ink.nx = nx*r;
        ink.ny = ny*r;
        ink.nz = area*r;
        const double sun = std::max(0., (-.45*ink.nx-.82*ink.ny+.65*ink.nz)/std::sqrt(1.2974));
        const double light = .74+.30*sun+.11*ink.nz-.085*ink.ny-.055*ink.nx;
        ink.part = data[0];
        ink.fresh = data[1];
        const int col = data[2];
        ink.light = ink.fresh && (col==15 || col==71 || col==7 || col==151 || col==135 || col==179 || col==383 || col==494);
        double grey = 0;
        for (int k=0;k<3;k++) {
            double value = std::min(250.,palette[3*col+k]*light);
            grey += value*.11;
            ink.rgb[k] = value;
        }
        if (!ink.fresh) {
            ink.rgb[0] = grey+156; ink.rgb[1] = grey+163; ink.rgb[2] = grey+171;
        }
        for (int v=c;v<=d;v++) for (int u=a;u<=b;u++) {
            const double s = ((u-x)*ey-(v-y)*ex)*f;
            const double t = (dx*(v-y)-dy*(u-x))*f;
            if (s< -1e-7 || t< -1e-7 || s+t>1.0000001) continue;
            Pixel &dst = buffer[v*W+u];
            ink.z = p[2]+s*dz+t*ez;
            if (ink.z > dst.z) dst=ink;
        }
    }
    const int dark[]={125,138,150}, pale[]={112,124,136}, line[]={38,50,60};
    const int radius = std::max(2, int(std::round(1.6*ss)));
    // Only the light pieces cast dark outlines. Mark their exposed edges
    // before sampling, avoiding an all-neighbours search on blank pixels.
    std::vector<uint8_t> contour(W*H);
    for (int v=0;v<H;v++) for (int u=0;u<W;u++) {
        const Pixel &q=buffer[v*W+u];
        if (!q.light) continue;
        for (int j=std::max(0,v-radius);j<=std::min(v+radius,H-1);j++)
            for (int i=std::max(0,u-radius);i<=std::min(u+radius,W-1);i++) {
                const Pixel &p=buffer[j*W+i];
                if (q.part!=p.part && q.z>p.z-1 && (u-i)*(u-i)+(v-j)*(v-j)<=radius*radius)
                    contour[j*W+i]=1;
            }
    }
    for (int y=0;y<h;y++) for (int x=0;x<w;x++) {
        double sum[3]={};
        auto &centre=buffer[(y*W+x)*ss];
        depth[y*w+x]=centre.z;
        fresh[y*w+x]=centre.fresh;
        for (int v=y*ss;v<(y+1)*ss;v++) for (int u=x*ss;u<(x+1)*ss;u++) {
            const Pixel &p = buffer[v*W+u];
            mask[v*W+u] = p.part>=0;
            const bool outline=contour[v*W+u];
            if (outline || p.part<0) {
                for (int k=0;k<3;k++) sum[k]+=outline ? line[k] : 255;
                continue;
            }
            double edge=0;
            const int here = v*W+u;
            for (int delta : {1,-1,W,-W}) {
                int at=here+delta;
                if (at<0 || at>=W*H) continue;
                const auto &q=buffer[at];
                if (p.z-q.z>3) edge=.8;
                else if (p.part!=q.part) edge=std::max(edge,.55);
                else if (std::abs(p.z-q.z)<3 && p.nx*q.nx+p.ny*q.ny+p.nz*q.nz<.72) edge=std::max(edge,.42);
            }
            const int *stroke = !p.fresh ? pale : p.rgb[0]+p.rgb[1]+p.rgb[2]<225 ? dark : line;
            for (int k=0;k<3;k++) sum[k]+=p.rgb[k]*(1-edge)+stroke[k]*edge;
        }
        for (int k=0;k<3;k++) *out++ = sum[k]/(ss*ss);
    }
}

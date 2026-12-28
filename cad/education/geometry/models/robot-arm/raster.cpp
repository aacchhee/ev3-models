// Orthographic depth buffer for the H25 guide. The drawing tools supply the
// projected LDraw triangles, colours, scale and camera. Each pixel samples at
// its centre. Emit depth and ownership too, for clipping arrows and sockets.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
struct Surface {
    float z = -1e9f;
    float nx, ny, nz, r, g, b;
    int owner = -1;
    bool light, fresh;
};
}
extern "C" void raster(int w, int h, int ss, const float *triangle, int count,
                       const uint8_t *colours, const int *owners, const uint8_t *fresh,
                       const uint8_t *light, uint8_t *rgb, float *depth,
                       uint8_t *mask, uint8_t *coverage) {
    const int W = w * ss, H = h * ss;
    std::vector<Surface> buffer(W * H);
    for (int t = 0; t < count; ++t) {
        const float *v = triangle + 9*t;
        float x = v[0], y = v[1], z = v[2];
        float dx = v[3]-x, dy = v[4]-y, dz = v[5]-z;
        float ux = v[6]-x, uy = v[7]-y, uz = v[8]-z;
        float area = dx*uy - dy*ux;
        if (std::abs(area) < 1e-7f) continue;
        float nx = dy*uz - dz*uy, ny = dz*ux - dx*uz, nz = area;
        float length = std::copysign(std::sqrt(nx*nx + ny*ny + nz*nz), nz);
        nx /= length; ny /= length; nz /= length;
        int xmin = std::max(0, (int)std::floor(std::min({x,v[3],v[6]})));
        int xmax = std::min(W-1, (int)std::ceil(std::max({x,v[3],v[6]})));
        int ymin = std::max(0, (int)std::floor(std::min({y,v[4],v[7]})));
        int ymax = std::min(H-1, (int)std::ceil(std::max({y,v[4],v[7]})));
        float sun = std::max(0.f, -.395f*nx - .719f*ny + .57f*nz);
        float lum = .74f + .30f*sun + .11f*nz - .085f*ny - .055f*nx;
        float r = std::min(250.f, lum*colours[3*t]), g = std::min(250.f, lum*colours[3*t+1]);
        float b = std::min(250.f, lum*colours[3*t+2]);
        if (!fresh[t]) { r = 156 + .11f*(r+g+b); g = r + 7; b = r + 15; }
        for (int j = ymin; j <= ymax; ++j) for (int i = xmin; i <= xmax; ++i) {
            float p = i + .5f - x, q = j + .5f - y;
            float a = (p*uy - q*ux)/area, c = (dx*q - dy*p)/area;
            if (a < 0 || c < 0 || a+c > 1) continue;
            float Z = z + a*dz + c*uz;
            auto &s = buffer[j*W+i];
            if (Z > s.z) s = {Z,nx,ny,nz,r,g,b,owners[t],bool(light[t]),bool(fresh[t])};
        }
    }
    for (int y = 0; y < h; ++y) for (int x = 0; x < w; ++x) {
        int off = y*w+x;
        float R=0,G=0,B=0;
        for (int j = y*ss; j < (y+1)*ss; ++j) for (int i = x*ss; i < (x+1)*ss; ++i) {
            int index = j*W+i;
            const auto &s = buffer[index];
            if (i == x*ss && j == y*ss) { depth[off] = s.z; mask[off] = s.fresh; }
            coverage[index] = s.owner >= 0;
            bool outline = false;
            float edge = 0;
            if (i >= ss && j >= ss && i < W-ss && j < H-ss) {
                for (int d : {-1,1,-W,W}) {
                    const auto &a = buffer[index+d];
                    if (a.owner != s.owner || s.z > a.z + 3) edge = .48f;
                    else if (a.nx*s.nx+a.ny*s.ny+a.nz*s.nz < .72f) edge = std::max(.31f,edge);
                    const auto &l = buffer[index+d*ss];
                    if (l.light && l.fresh && l.owner != s.owner && l.z >= s.z - 1) outline = true;
                }
            }
            if (outline) { R+=38; G+=50; B+=60; }
            else if (s.owner < 0) { R+=255; G+=255; B+=255; }
            else {
                float line = !s.fresh ? 112.f : s.r+s.g+s.b < 225 ? 125.f : 38.f;
                R+=s.r*(1-edge)+line*edge;
                G+=s.g*(1-edge)+(line+12)*edge;
                B+=s.b*(1-edge)+(line+22)*edge;
            }
        }
        rgb[3*off] = std::round(R/(ss*ss));
        rgb[3*off+1] = std::round(G/(ss*ss));
        rgb[3*off+2] = std::round(B/(ss*ss));
    }
}

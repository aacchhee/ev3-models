// Orthographic depth buffer for the guide's many repeated light-grey EV3 parts.
#include <algorithm>
#include <cmath>
#include <cstdint>

extern "C" void project(int w, int h, int offset, int count,
                        double x0, double y0, double scale,
                        const double* tri, float* depth, int64_t* ids) {
    for (int f = 0; f < count; ++f, tri += 9) {
        const double x = (tri[0] - x0)*scale - .5, y = (tri[1] - y0)*scale - .5;
        const double dx = (tri[3] - tri[0])*scale, dy = (tri[4] - tri[1])*scale;
        const double ex = (tri[6] - tri[0])*scale, ey = (tri[7] - tri[1])*scale;
        const double det = dx*ey - dy*ex;
        if (std::abs(det) < 1e-12) continue;
        const int l = std::max(0, (int)std::ceil(x + std::min({0., dx, ex})));
        const int r = std::min(w-1, (int)std::floor(x + std::max({0., dx, ex})));
        if (l > r) continue;
        const int t = std::max(0, (int)std::ceil(y + std::min({0., dy, ey})));
        const int b = std::min(h-1, (int)std::floor(y + std::max({0., dy, ey})));
        for (int j = t; j <= b; ++j) {
            for (int i = l; i <= r; ++i) {
                const double u = ((i-x)*ey - (j-y)*ex)/det;
                const double v = ((j-y)*dx - (i-x)*dy)/det;
                if (u < -1e-9 || v < -1e-9 || u+v > 1+1e-9) continue;
                const float d = -(tri[2] + u*(tri[5]-tri[2]) + v*(tri[8]-tri[2]));
                if (d < depth[j*w+i]) {
                    depth[j*w+i] = d;
                    ids[j*w+i] = f + offset;
                }
            }
        }
    }
}

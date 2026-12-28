// Fused implementation of the NumPy edge, contour and supersampling passes in draw.raster.
// The ray hits, shading and colour rules are supplied by the Python renderer.
#include <algorithm>
#include <cmath>
#include <cstdint>

extern "C" void pixels(int h, int w, int ss, int k, const float* d, const int64_t* id,
                        const bool* ok, const double* normals, const double* shade,
                        const int64_t* owner, const bool* fresh, const bool* light_face,
                        double* rgb) {
    const int width = w / ss;
    const int extent = h * w;
    const double dark[] = {38, 50, 60}, grey[] = {112, 124, 136}, light[] = {125, 138, 150};
    for (int y = 0; y < h; ++y) {
        for (int x = 0; x < w; ++x) {
            const int i = y*w + x;
            const auto face = id[i];
            const auto part = ok[i] ? owner[face] : -1;
            double* dst = rgb + 3*((y/ss)*width + x/ss);
            bool outline = false;
            for (int dy = -k; dy <= k && !outline; ++dy) {
                int row = y+dy;
                if (row < 0) row += h;
                if (row >= h) row -= h;
                for (int dx = -k; dx <= k; ++dx) {
                    if (dx*dx + dy*dy > k*k) continue;
                    int col = x+dx;
                    if (col < 0) col += w;
                    if (col >= w) col -= w;
                    const int j = row*w + col;
                    if (ok[j] && light_face[id[j]] && owner[id[j]] != part && d[j] < d[i]+1.f) {
                        outline = true;
                        break;
                    }
                }
            }
            if (outline || !ok[i]) {
                for (int c = 0; c < 3; ++c) dst[c] += outline ? dark[c] : 255;
                continue;
            }
            const double* normal = normals + 3*face;
            const int neighbours[] = {y == 0 ? i+extent-w : i-w, y+1 == h ? x : i+w,
                                      x == 0 ? i+w-1 : i-1, x+1 == w ? i-w+1 : i+1};
            double edge = 0;
            for (int j : neighbours) {
                const float gap = d[j]-d[i];
                if (gap > 3) { edge = .8; break; }
                if (!ok[j] || part != owner[id[j]]) edge = std::max(.55, edge);
                if (std::abs(gap) < 3 && edge < .42) {
                    const double* other = normals + 3*id[j];
                    if (normal[0]*other[0] + normal[1]*other[1] + normal[2]*other[2] < .72)
                        edge = .42;
                }
            }
            const double* colour = shade + 3*face;
            const double* ink = !fresh[face] ? grey :
                (colour[0]+colour[1]+colour[2] < 225 ? light : dark);
            for (int c = 0; c < 3; ++c)
                dst[c] += colour[c]*(1-edge) + ink[c]*edge;
        }
    }
}

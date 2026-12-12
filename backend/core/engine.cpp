#include <cstddef>
#include <cmath>

extern "C" {

int gpu_on_vector_add(const double* a, const double* b, double* out, std::size_t n) {
    if (!a || !b || !out) return 1;
    for (std::size_t i = 0; i < n; ++i) out[i] = a[i] + b[i];
    return 0;
}

int gpu_on_vector_scale(const double* a, double factor, double* out, std::size_t n) {
    if (!a || !out || !std::isfinite(factor)) return 1;
    for (std::size_t i = 0; i < n; ++i) out[i] = a[i] * factor;
    return 0;
}

int gpu_on_dot(const double* a, const double* b, double* result, std::size_t n) {
    if (!a || !b || !result) return 1;
    double sum = 0.0;
    for (std::size_t i = 0; i < n; ++i) sum += a[i] * b[i];
    *result = sum;
    return 0;
}

}

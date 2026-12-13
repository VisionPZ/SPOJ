#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstring>
#include <vector>

namespace {

using Complex = std::complex<double>;

void transform(std::vector<Complex>& values, bool inverse) {
    const int size = static_cast<int>(values.size());
    for (int i = 1, j = 0; i < size; ++i) {
        int bit = size >> 1;
        for (; j & bit; bit >>= 1) {
            j ^= bit;
        }
        j ^= bit;
        if (i < j) {
            std::swap(values[i], values[j]);
        }
    }
    const double pi = std::acos(-1.0);
    for (int length = 2; length <= size; length <<= 1) {
        const double angle = 2.0 * pi / length * (inverse ? -1.0 : 1.0);
        const Complex step(std::cos(angle), std::sin(angle));
        const int half = length >> 1;
        for (int start = 0; start < size; start += length) {
            Complex factor(1.0, 0.0);
            for (int k = 0; k < half; ++k) {
                const Complex even = values[start + k];
                const Complex odd = values[start + k + half] * factor;
                values[start + k] = even + odd;
                values[start + k + half] = even - odd;
                factor *= step;
            }
        }
    }
    if (inverse) {
        for (Complex& value : values) {
            value /= static_cast<double>(size);
        }
    }
}

}

int main() {
    std::vector<char> text(100001, '\0');
    if (std::scanf("%100000s", text.data()) != 1) {
        return 0;
    }
    const int n = static_cast<int>(std::strlen(text.data()));
    int size = 1;
    while (size < 2 * n - 1) {
        size <<= 1;
    }
    std::vector<Complex> sum(size, Complex(0.0, 0.0));
    for (char letter = 'a'; letter <= 'c'; ++letter) {
        std::vector<Complex> values(size, Complex(0.0, 0.0));
        for (int i = 0; i < n; ++i) {
            if (text[i] == letter) {
                values[i] = Complex(1.0, 0.0);
            }
        }
        transform(values, false);
        for (int i = 0; i < size; ++i) {
            values[i] *= std::conj(values[i]);
        }
        transform(values, true);
        for (int i = 0; i < size; ++i) {
            sum[i] += values[i];
        }
    }
    int best = -1;
    std::vector<int> positions;
    for (int i = 1; i <= n; ++i) {
        int matches = 0;
        if (i < n) {
            matches = static_cast<int>(std::llround(sum[i].real()));
        }
        if (matches > best) {
            best = matches;
            positions.assign(1, i);
        } else if (matches == best) {
            positions.push_back(i);
        }
    }
    std::printf("%d\n", best);
    for (std::size_t i = 0; i < positions.size(); ++i) {
        if (i != 0) {
            std::printf(" ");
        }
        std::printf("%d", positions[i]);
    }
    std::printf("\n");
    return 0;
}

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <vector>

namespace {

using Complex = std::complex<double>;

void transform(std::vector<Complex>& values, bool inverse) {
  const int size = static_cast<int>(values.size());
  for (int index = 1, target = 0; index < size; index++) {
    int bit = size >> 1;
    while (target & bit) {
      target ^= bit;
      bit >>= 1;
    }
    target ^= bit;
    if (index < target) {
      std::swap(values[index], values[target]);
    }
  }
  for (int length = 2; length <= size; length <<= 1) {
    const double angle = 2.0 * std::acos(-1.0) / static_cast<double>(length) *
                         (inverse ? -1.0 : 1.0);
    const Complex step(std::cos(angle), std::sin(angle));
    for (int start = 0; start < size; start += length) {
      Complex weight(1.0, 0.0);
      for (int offset = 0; offset < length / 2; offset++) {
        const Complex even = values[start + offset];
        const Complex odd = values[start + offset + length / 2] * weight;
        values[start + offset] = even + odd;
        values[start + offset + length / 2] = even - odd;
        weight *= step;
      }
    }
  }
  if (inverse) {
    const double scale = 1.0 / static_cast<double>(size);
    for (Complex& value : values) {
      value *= scale;
    }
  }
}

}

int main() {
  constexpr int kOffset = 20000;
  constexpr int kSpan = 6 * kOffset + 1;
  constexpr int kSize = 1 << 17;
  int count;
  if (std::scanf("%d", &count) != 1) {
    return 0;
  }
  std::vector<Complex> first(kSize);
  std::vector<Complex> second(kSize);
  std::vector<int> cubic(kSpan);
  for (int index = 0; index < count; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) {
      return 0;
    }
    const int shifted = value + kOffset;
    first[shifted] += 1.0;
    second[2 * shifted] += 1.0;
    cubic[3 * shifted] += 1;
  }
  transform(first, false);
  transform(second, false);
  for (int index = 0; index < kSize; index++) {
    const Complex value = first[index];
    first[index] = value * value * value - 3.0 * value * second[index];
  }
  transform(first, true);
  for (int index = 0; index < kSpan; index++) {
    const long long ordered =
        std::llround(first[index].real()) + 2LL * cubic[index];
    if (ordered > 0) {
      std::printf("%d : %lld\n", index - 3 * kOffset, ordered / 6);
    }
  }
  return 0;
}

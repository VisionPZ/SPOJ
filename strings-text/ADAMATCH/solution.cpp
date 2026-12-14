#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstring>
#include <vector>

using Complex = std::complex<double>;
using Vector = std::vector<Complex>;

namespace {

const int MAX_LENGTH = 500000;
const double PI = std::acos(-1.0);

void transform(Vector& values, bool invert) {
  int size = static_cast<int>(values.size());
  for (int index = 1, reversed = 0; index < size; index++) {
    int bit = size >> 1;
    for (; reversed & bit; bit >>= 1) reversed ^= bit;
    reversed ^= bit;
    if (index < reversed) std::swap(values[index], values[reversed]);
  }
  for (int length = 2; length <= size; length <<= 1) {
    double angle = 2 * PI / length * (invert ? -1.0 : 1.0);
    Complex step(std::cos(angle), std::sin(angle));
    for (int start = 0; start < size; start += length) {
      Complex root(1.0, 0.0);
      for (int offset = 0; offset < length / 2; offset++) {
        Complex even = values[start + offset];
        Complex odd = values[start + offset + length / 2] * root;
        values[start + offset] = even + odd;
        values[start + offset + length / 2] = even - odd;
        root *= step;
      }
    }
  }
  if (invert) {
    for (Complex& value : values) value /= size;
  }
}

int minimalDistance(const char* first, const char* second) {
  int outer = static_cast<int>(std::strlen(first));
  int inner = static_cast<int>(std::strlen(second));
  int size = 1;
  while (size < outer + inner) size <<= 1;
  int alignments = outer - inner + 1;
  Vector matches(alignments, Complex(0.0, 0.0));
  for (int group = 0; group < 2; group++) {
    char realSymbol = group == 0 ? 'A' : 'G';
    char imagSymbol = group == 0 ? 'C' : 'T';
    Vector left(size, Complex(0.0, 0.0));
    Vector right(size, Complex(0.0, 0.0));
    for (int index = 0; index < outer; index++) {
      if (first[index] == realSymbol) left[index] += Complex(1.0, 0.0);
      if (first[index] == imagSymbol) left[index] += Complex(0.0, 1.0);
    }
    for (int index = 0; index < inner; index++) {
      char symbol = second[inner - 1 - index];
      if (symbol == realSymbol) right[index] += Complex(1.0, 0.0);
      if (symbol == imagSymbol) right[index] -= Complex(0.0, 1.0);
    }
    transform(left, false);
    transform(right, false);
    for (int index = 0; index < size; index++) left[index] *= right[index];
    transform(left, true);
    for (int start = 0; start < alignments; start++) {
      matches[start] += left[start + inner - 1];
    }
  }
  int best = inner;
  for (int start = 0; start < alignments; start++) {
    int matched = static_cast<int>(std::lround(matches[start].real()));
    best = std::min(best, inner - matched);
  }
  return best;
}

}

int main() {
  static char first[MAX_LENGTH + 1];
  static char second[MAX_LENGTH + 1];
  while (std::scanf("%500000s", first) == 1 &&
         std::scanf("%500000s", second) == 1) {
    std::printf("%d\n", minimalDistance(first, second));
  }
  return 0;
}

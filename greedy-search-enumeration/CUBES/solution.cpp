#include <cstdio>
#include <vector>

int main() {
  const int maxBase = 100;
  const int cubeLimit = maxBase * maxBase * maxBase;
  const int blockLimit = 1 << 13;

  std::vector<unsigned char> baseOfCube(cubeLimit + 1, 0);
  for (int base = 2; base <= maxBase; ++base)
    baseOfCube[base * base * base] = static_cast<unsigned char>(base);

  char outputBlock[blockLimit];
  int outputLength = 0;

  for (int a = 2; a <= maxBase; ++a) {
    int a3 = a * a * a;
    for (int b = 2; b < a; ++b) {
      int b3 = b * b * b;
      if (b3 * 3 > a3) break;
      for (int c = b; c < a; ++c) {
        int c3 = c * c * c;
        int remainder = a3 - b3 - c3;
        if (remainder < c3) break;
        int d = baseOfCube[remainder];
        if (d >= c)
          outputLength += snprintf(outputBlock + outputLength,
                                   blockLimit - outputLength,
                                   "Cube = %d, Triple = (%d,%d,%d)\n", a, b, c, d);
      }
    }
  }

  fwrite(outputBlock, 1, outputLength, stdout);
  return 0;
}

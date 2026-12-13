#include <cstdio>

namespace {

constexpr int kMod = 100000007;
constexpr int kBits = 10;

int reduce(int value, const int* basis) {
  for (int bit = kBits - 1; bit >= 0; bit--) {
    if (((value >> bit) & 1) == 0) continue;
    if (basis[bit] == 0) return value;
    value ^= basis[bit];
  }
  return 0;
}

long long powerOfTwo(int exponent) {
  long long result = 1;
  for (int index = 0; index < exponent; index++) result = result * 2 % kMod;
  return result;
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int n;
    int m;
    if (std::scanf("%d %d", &n, &m) != 2) return 0;
    int basis[kBits] = {0};
    int rank = 0;
    for (int index = 0; index < n; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      int reduced = value;
      for (int bit = kBits - 1; bit >= 0; bit--) {
        if (((reduced >> bit) & 1) == 0) continue;
        if (basis[bit] == 0) {
          basis[bit] = reduced;
          rank++;
          break;
        }
        reduced ^= basis[bit];
      }
    }
    int blocked = 0;
    for (int index = 0; index < m; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      if (reduce(value, basis) == 0) blocked++;
    }
    long long total = powerOfTwo(n);
    long long perValue = powerOfTwo(n - rank);
    long long good = (total - static_cast<long long>(blocked) * perValue) % kMod;
    if (good < 0) good += kMod;
    std::printf("Case %d: %lld\n", caseIndex, good);
  }
  return 0;
}

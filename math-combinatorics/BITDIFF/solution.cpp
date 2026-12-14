#include <cstdint>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    long long ones[32] = {0};
    for (int index = 0; index < elementCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      std::uint32_t bits = static_cast<std::uint32_t>(value);
      while (bits != 0) {
        int bit = __builtin_ctz(bits);
        ones[bit]++;
        bits &= bits - 1;
      }
    }
    long long total = 0;
    for (int bit = 0; bit < 32; bit++) {
      total += 2 * ones[bit] * (elementCount - ones[bit]);
    }
    std::printf("Case %d: %d\n", caseIndex, static_cast<int>(total % 10000007));
  }
  return 0;
}

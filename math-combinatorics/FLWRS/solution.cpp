#include <cstdio>
#include <vector>

int main() {
  int potCount;
  while (std::scanf("%d", &potCount) == 1) {
    long long modulus;
    if (std::scanf("%lld", &modulus) != 1) return 0;
    int bondCount = potCount - 1;
    std::vector<long long> factorial(potCount + 1);
    factorial[0] = 1 % modulus;
    for (int index = 1; index <= potCount; index++) {
      factorial[index] = factorial[index - 1] * index % modulus;
    }
    std::vector<long long> endFree(bondCount + 1, 0);
    std::vector<long long> endTaken(bondCount + 1, 0);
    endFree[0] = 1 % modulus;
    for (int bond = 0; bond < bondCount; bond++) {
      for (int chosen = bond; chosen >= 0; chosen--) {
        endTaken[chosen + 1] = (2 * endFree[chosen] + endTaken[chosen]) % modulus;
        endFree[chosen] = (endFree[chosen] + endTaken[chosen]) % modulus;
      }
    }
    long long answer = 0;
    for (int chosen = 0; chosen <= bondCount; chosen++) {
      long long ways = (endFree[chosen] + endTaken[chosen]) % modulus;
      long long term = ways * factorial[potCount - chosen] % modulus;
      if (chosen % 2 == 0) {
        answer = (answer + term) % modulus;
      } else {
        answer = (answer - term + modulus) % modulus;
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}

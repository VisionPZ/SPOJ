#include <cstdint>
#include <cstdio>
#include <vector>

static const int maxN = 10000;
static const int limbBase = 1000000000;

int main() {
  static bool composite[maxN + 1];
  std::vector<int> primes;
  for (int value = 2; value <= maxN; value++) {
    if (composite[value]) continue;
    primes.push_back(value);
    for (int multiple = value * value; multiple <= maxN; multiple += value) {
      composite[multiple] = true;
    }
  }

  int n;
  while (std::scanf("%d", &n) == 1 && n != 0) {
    std::vector<int> limbs;
    limbs.push_back(1);
    for (int prime : primes) {
      if (prime > n) break;
      long long exponent = 0;
      long long power = prime;
      while (power <= n) {
        exponent += n / power;
        power *= prime;
      }
      const long long factor = 2 * exponent + 1;
      if (factor == 1) continue;
      long long carry = 0;
      for (size_t index = 0; index < limbs.size(); index++) {
        const long long current = static_cast<long long>(limbs[index]) * factor + carry;
        limbs[index] = static_cast<int>(current % limbBase);
        carry = current / limbBase;
      }
      while (carry > 0) {
        limbs.push_back(static_cast<int>(carry % limbBase));
        carry /= limbBase;
      }
    }
    std::printf("%d", limbs.back());
    for (int index = static_cast<int>(limbs.size()) - 2; index >= 0; index--) {
      std::printf("%09d", limbs[index]);
    }
    std::printf("\n");
  }
  return 0;
}

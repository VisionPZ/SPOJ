#include <cmath>
#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  const long long modulus = 1000000007LL;
  while (caseCount--) {
    long long number;
    if (std::scanf("%lld", &number) != 1) return 0;
    long long root = static_cast<long long>(std::sqrt(static_cast<double>(number)));
    while ((root + 1) * (root + 1) <= number) root++;
    while (root * root > number) root--;
    long long lowerSum = 0;
    for (long long x = 1; x <= root; x++) lowerSum += x * (number / x);
    lowerSum %= modulus;
    long long quotientCount = number / (root + 1);
    long long upperSum = 0;
    for (long long quotient = 1; quotient <= quotientCount; quotient++) {
      long long value = number / quotient;
      upperSum += value * (value + 1) / 2 % modulus;
    }
    upperSum %= modulus;
    long long midTriangle = root * (root + 1) / 2 % modulus;
    long long tailSum = (upperSum - (quotientCount % modulus) * midTriangle % modulus
                         + modulus) % modulus;
    std::printf("%lld\n", (lowerSum + tailSum) % modulus);
  }
  return 0;
}

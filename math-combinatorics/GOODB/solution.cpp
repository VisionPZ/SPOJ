#include <cstdio>

namespace {
constexpr long long kMod = 1000000007LL;

long long factorial(int value) {
  long long result = 1;
  for (int index = 2; index <= value; ++index) {
    result = result * index % kMod;
  }
  return result;
}

long long modPower(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if ((exponent & 1) != 0) {
      result = result * base % kMod;
    }
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}

long long multinomial(int total, int first, int second, int third) {
  if (first < 0 || second < 0 || third < 0) {
    return 0;
  }
  if (first + second + third != total) {
    return 0;
  }
  const long long denominator =
      factorial(first) * factorial(second) % kMod * factorial(third) % kMod;
  return factorial(total) * modPower(denominator, kMod - 2) % kMod;
}
}

int main() {
  int total = 0;
  int wrongAnswer = 0;
  int timeLimit = 0;
  int runtimeError = 0;
  if (std::scanf("%d %d %d %d", &total, &wrongAnswer, &timeLimit,
                 &runtimeError) != 4) {
    return 0;
  }
  std::printf("%lld\n", multinomial(total, wrongAnswer, timeLimit, runtimeError));
  return 0;
}

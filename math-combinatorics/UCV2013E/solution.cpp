#include <cstdio>

constexpr long long kMod = 1000000007LL;
constexpr int kMaxSteps = 25000;

long long factorial[kMaxSteps + 1];
long long inverseFactorial[kMaxSteps + 1];

long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if (exponent % 2 == 1) result = result * base % kMod;
    base = base * base % kMod;
    exponent /= 2;
  }
  return result;
}

int main() {
  factorial[0] = 1;
  for (int index = 1; index <= kMaxSteps; index++) {
    factorial[index] = factorial[index - 1] * index % kMod;
  }
  inverseFactorial[kMaxSteps] = power(factorial[kMaxSteps], kMod - 2);
  for (int index = kMaxSteps; index > 0; index--) {
    inverseFactorial[index - 1] = inverseFactorial[index] * index % kMod;
  }
  int dimensions;
  while (std::scanf("%d", &dimensions) == 1 && dimensions != 0) {
    int start[50];
    int target[50];
    for (int index = 0; index < dimensions; index++) {
      if (std::scanf("%d", &start[index]) != 1) return 0;
    }
    for (int index = 0; index < dimensions; index++) {
      if (std::scanf("%d", &target[index]) != 1) return 0;
    }
    int total = 0;
    long long answer = 1;
    bool blocked = false;
    for (int index = 0; index < dimensions; index++) {
      int difference = target[index] - start[index];
      if (difference < 0) {
        blocked = true;
      } else {
        total += difference;
        answer = answer * inverseFactorial[difference] % kMod;
      }
    }
    if (blocked) {
      std::printf("0\n");
    } else {
      std::printf("%lld\n", answer * factorial[total] % kMod);
    }
  }
  return 0;
}

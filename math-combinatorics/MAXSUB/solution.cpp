#include <climits>
#include <cstdio>

namespace {
constexpr long long kMod = 1000000009LL;

long long power_mod(long long base, long long exponent) {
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
}

int main() {
  int test_count;
  if (std::scanf("%d", &test_count) != 1) {
    return 0;
  }
  while (test_count-- > 0) {
    int element_count;
    if (std::scanf("%d", &element_count) != 1) {
      return 1;
    }
    long long positive_sum = 0;
    long long zero_count = 0;
    long long maximum = LLONG_MIN;
    long long maximum_count = 0;
    bool has_positive = false;
    for (int index = 0; index < element_count; ++index) {
      long long value;
      if (std::scanf("%lld", &value) != 1) {
        return 1;
      }
      if (value > 0) {
        has_positive = true;
        positive_sum += value;
      } else if (value == 0) {
        ++zero_count;
      }
      if (value > maximum) {
        maximum = value;
        maximum_count = 1;
      } else if (value == maximum) {
        ++maximum_count;
      }
    }
    long long total = 0;
    long long count = 0;
    if (has_positive) {
      total = positive_sum;
      count = power_mod(2, zero_count);
    } else if (zero_count > 0) {
      total = 0;
      count = (power_mod(2, zero_count) - 1 + kMod) % kMod;
    } else {
      total = maximum;
      count = maximum_count % kMod;
    }
    std::printf("%lld %lld\n", total, count);
  }
  return 0;
}

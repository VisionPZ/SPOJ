#include <cstdio>

long long whirligigTotal(long long limit) {
  long long total = 0;
  for (long long bit = 1; bit <= limit; bit <<= 1) {
    total += bit * (limit / bit - limit / (bit << 1));
  }
  return total;
}

int main() {
  long long first, last;
  if (std::scanf("%lld %lld", &first, &last) != 2) return 0;
  std::printf("%lld\n", whirligigTotal(last) - whirligigTotal(first - 1));
  return 0;
}

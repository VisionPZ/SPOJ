#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    int digits;
    if (std::scanf("%d", &digits) != 1) return 0;
    unsigned long long scaled;
    if (digits <= 100) {
      unsigned long long increasing = 1;
      for (int factor = 1; factor <= 8; ++factor) {
        increasing = increasing * static_cast<unsigned long long>(digits + factor) /
                     static_cast<unsigned long long>(factor);
      }
      unsigned __int128 count = increasing;
      unsigned __int128 decreasing =
          count * static_cast<unsigned __int128>(digits + 9) / 9 - 1;
      unsigned __int128 numerator = decreasing * 1000000;
      scaled = static_cast<unsigned long long>((2 * numerator + count) / (2 * count));
    } else {
      unsigned long long value =
          static_cast<unsigned long long>(digits + 9) * 1000000ULL;
      scaled = value / 9;
      if ((value % 9) * 2 >= 9) ++scaled;
    }
    std::printf("%llu.%06llu\n", scaled / 1000000, scaled % 1000000);
  }
  return 0;
}

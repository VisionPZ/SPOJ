#include <cstdio>

int main() {
  long long n;
  if (std::scanf("%lld", &n) != 1) return 0;
  const unsigned long long mod = 109546051211ULL;
  unsigned long long factorial = 1;
  unsigned long long product = 1;
  for (long long i = 1; i <= n && product != 0; ++i) {
    factorial = static_cast<unsigned long long>(
        static_cast<unsigned __int128>(factorial) * static_cast<unsigned long long>(i) % mod);
    product = static_cast<unsigned long long>(
        static_cast<unsigned __int128>(product) * factorial % mod);
  }
  std::printf("%llu\n", product);
  return 0;
}

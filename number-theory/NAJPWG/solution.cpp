#include <cstdio>

const int LIMIT = 100000;

int phi[LIMIT + 1];
long long coprime[LIMIT + 1];
char output_buffer[1 << 20];

int main() {
  std::setvbuf(stdout, output_buffer, _IOFBF, sizeof(output_buffer));
  for (int value = 0; value <= LIMIT; ++value) phi[value] = value;
  for (int prime = 2; prime <= LIMIT; ++prime) {
    if (phi[prime] != prime) continue;
    for (int multiple = prime; multiple <= LIMIT; multiple += prime) {
      phi[multiple] -= phi[multiple] / prime;
    }
  }
  coprime[1] = 1;
  for (int value = 2; value <= LIMIT; ++value) {
    coprime[value] = coprime[value - 1] + phi[value];
  }
  int tests;
  if (std::scanf("%d", &tests) != 1) return 0;
  for (int index = 1; index <= tests; ++index) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    long long pairs = static_cast<long long>(n) * (n + 1) / 2;
    std::printf("Case %d: %lld\n", index, pairs - coprime[n]);
  }
  return 0;
}

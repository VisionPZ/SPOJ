#include <cstdio>
#include <cstring>

int main() {
  static bool generated[1000000];
  std::memset(generated, 0, sizeof generated);
  for (int n = 1; n < 1000000; ++n) {
    int next = n;
    for (int digits = n; digits > 0; digits /= 10) next += digits % 10;
    if (next < 1000000) generated[next] = true;
  }
  for (int n = 1; n < 1000000; ++n)
    if (!generated[n]) std::printf("%d\n", n);
  return 0;
}

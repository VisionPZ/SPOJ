#include <cstddef>
#include <cstdio>
#include <cstring>

typedef unsigned long long u64;

static u64 gcd64(u64 x, u64 y) {
  while (y != 0) {
    u64 r = x % y;
    x = y;
    y = r;
  }
  return x;
}

int main() {
  int t;
  if (std::scanf("%d", &t) != 1) return 0;
  static char buffer[1 << 20];
  while (t-- > 0) {
    u64 n = 0;
    u64 a = 0;
    u64 b = 0;
    if (std::scanf("%llu %llu %llu", &n, &a, &b) != 3) return 0;
    u64 g = gcd64(a, b);
    char digits[24];
    int len = std::snprintf(digits, sizeof digits, "%llu", n);
    if (len <= 0) return 0;
    std::size_t d = static_cast<std::size_t>(len);
    std::memcpy(buffer, digits, d);
    std::size_t used = d;
    std::size_t copies = 1;
    while (used * 2 <= sizeof buffer) {
      std::memcpy(buffer + used, buffer, used);
      used *= 2;
      copies *= 2;
    }
    while (g >= copies) {
      if (std::fwrite(buffer, 1, used, stdout) != used) return 0;
      g -= copies;
    }
    std::size_t tail = 0;
    for (u64 k = 0; k < g; k++) {
      std::memcpy(buffer + tail, digits, d);
      tail += d;
    }
    buffer[tail++] = '\n';
    if (std::fwrite(buffer, 1, tail, stdout) != tail) return 0;
  }
  return 0;
}

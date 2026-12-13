#include <cstdint>
#include <cstdio>
#include <cstring>

static const int LIMIT = 10004569;
static uint16_t spf[LIMIT + 1];

static char outbuf[1 << 16];
static size_t outlen;

static void flushOut() {
  if (outlen) {
    std::fwrite(outbuf, 1, outlen, stdout);
    outlen = 0;
  }
}

static void putInt(int value) {
  char tmp[12];
  int len = 0;
  do {
    tmp[len++] = char('0' + value % 10);
    value /= 10;
  } while (value);
  if (outlen + size_t(len) > sizeof(outbuf)) flushOut();
  while (len) outbuf[outlen++] = tmp[--len];
}

static void putStr(const char *text) {
  size_t len = std::strlen(text);
  if (outlen + len > sizeof(outbuf)) flushOut();
  std::memcpy(outbuf + outlen, text, len);
  outlen += len;
}

int main() {
  for (int i = 2; (long long)i * i <= LIMIT; ++i)
    if (spf[i] == 0)
      for (long long j = (long long)i * i; j <= LIMIT; j += i)
        if (spf[j] == 0) spf[j] = (uint16_t)i;

  int n;
  while (std::scanf("%d", &n) == 1 && n != 0) {
    putInt(n);
    putStr(" = ");
    int x = n;
    int first = 1;
    while (x > 1) {
      int p = spf[x] ? spf[x] : x;
      while (x % p == 0) {
        if (!first) putStr(" * ");
        putInt(p);
        first = 0;
        x /= p;
      }
    }

    int tau = 1;
    x = n;
    while (x > 1) {
      int p = spf[x] ? spf[x] : x;
      int exponent = 0;
      while (x % p == 0) {
        x /= p;
        ++exponent;
      }
      tau *= exponent + 1;
    }

    putStr("\nWith ");
    putInt(n);
    putStr(" marbles, ");
    putInt((tau + 1) / 2);
    putStr(" different rectangles can be constructed.\n");
  }
  flushOut();
  return 0;
}

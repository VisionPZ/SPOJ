#include <cstdio>
#include <cstring>
#include <cstdint>
#include <vector>

static const int ROOT = 46340;
static const int MAXW = 1000001;

struct FastInput {
  static const int SZ = 1 << 20;
  char buf[SZ];
  int len, pos;
  FastInput() : len(0), pos(0) {}
  inline int gc() {
    if (pos >= len) {
      len = (int)fread(buf, 1, SZ, stdin);
      pos = 0;
      if (len <= 0) return -1;
    }
    return buf[pos++];
  }
  int nextInt() {
    int c = gc();
    while (c != -1 && (c < '0' || c > '9')) c = gc();
    int v = 0;
    while (c >= '0' && c <= '9') {
      v = v * 10 + (c - '0');
      c = gc();
    }
    return v;
  }
};

static const size_t OUTSZ = 1u << 23;
static char outbuf[OUTSZ];
static size_t outpos = 0;

static inline void flushOut() {
  if (outpos) {
    fwrite(outbuf, 1, outpos, stdout);
    outpos = 0;
  }
}

static inline void writeInt(uint32_t v) {
  if (outpos + 12 > OUTSZ) flushOut();
  size_t p = outpos;
  do {
    outbuf[p++] = char('0' + (v % 10));
    v /= 10;
  } while (v);
  size_t a = outpos, b = p - 1;
  while (a < b) {
    char t = outbuf[a];
    outbuf[a] = outbuf[b];
    outbuf[b] = t;
    ++a;
    --b;
  }
  outbuf[p++] = '\n';
  outpos = p;
}

static std::vector<int> base;
static std::vector<unsigned char> marked((MAXW >> 1) + 4);

static void makeBase() {
  std::vector<unsigned char> comp(ROOT + 1, 0);
  for (int i = 2; i <= ROOT; ++i) {
    if (!comp[i]) {
      base.push_back(i);
      if ((int64_t)i * i <= ROOT)
        for (int64_t j = (int64_t)i * i; j <= ROOT; j += i) comp[(int)j] = 1;
    }
  }
}

static void solve(int64_t L, int64_t U) {
  if (L <= 2 && U >= 2) writeInt(2);
  int64_t firstOdd = L | 1;
  if (firstOdd < 3) firstOdd = 3;
  if (firstOdd > U) return;
  int64_t lastOdd = (U & 1) ? U : U - 1;
  if (lastOdd < firstOdd) return;
  int n = (int)((lastOdd - firstOdd) >> 1) + 1;

  if ((size_t)n > marked.size()) marked.resize((size_t)n + 2);
  memset(marked.data(), 0, (size_t)n);

  for (size_t idx = 1; idx < base.size(); ++idx) {
    int p = base[idx];
    int64_t pp = (int64_t)p * p;
    if (pp > U) break;
    int64_t start;
    if (pp > firstOdd)
      start = pp;
    else
      start = ((firstOdd + p - 1) / p) * (int64_t)p;
    if ((start & 1) == 0) start += p;
    for (int64_t v = start; v <= lastOdd; v += 2LL * p)
      marked.data()[(int)((v - firstOdd) >> 1)] = 1;
  }

  for (int i = 0; i < n; ++i)
    if (!marked.data()[i]) writeInt((uint32_t)(firstOdd + 2 * (int64_t)i));
}

int main() {
  makeBase();
  FastInput in;
  int t = in.nextInt();
  for (int k = 0; k < t; ++k) {
    int64_t L = in.nextInt();
    int64_t U = in.nextInt();
    solve(L, U);
  }
  flushOut();
  return 0;
}

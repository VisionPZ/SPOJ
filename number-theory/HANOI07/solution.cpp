#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>

static const int MAXH = 60;
static const int MAXM = 10;
static const int MAXC = 69;
static const int MAXS = 2370;
static const int SS = MAXS + 1;
static const int CS = MAXC + 2;
static const int BS = MAXM + 1;

static int64_t *tableWays;

static inline int maxCount(int lev, int bot) {
  int r = bot + lev - 1;
  return r > MAXC ? MAXC : r;
}

static inline int maxSum(int lev, int bot) {
  int r = lev * bot + lev * (lev - 1) / 2;
  return r > MAXS ? MAXS : r;
}

static void precompute() {
  size_t cells = (size_t)(MAXH + 1) * BS * SS;
  tableWays = (int64_t *)calloc(cells, sizeof(int64_t));

  size_t plane = (size_t)CS * SS;
  int64_t *cur = (int64_t *)calloc(plane, sizeof(int64_t));
  int64_t *nxt = (int64_t *)calloc(plane, sizeof(int64_t));

  for (int bot = 1; bot <= MAXM; ++bot) {
    memset(cur, 0, plane * sizeof(int64_t));
    cur[(size_t)bot * SS + bot] = 1;
    tableWays[((size_t)1 * BS + bot) * SS + bot] = 1;

    for (int lev = 2; lev <= MAXH; ++lev) {
      int nc = maxCount(lev, bot);
      int ns = maxSum(lev, bot);
      int pc = maxCount(lev - 1, bot);
      int ps = maxSum(lev - 1, bot);

      for (int c = 1; c <= nc; ++c)
        memset(nxt + (size_t)c * SS, 0, (size_t)(ns + 1) * sizeof(int64_t));

      for (int c = 1; c <= pc; ++c) {
        const int64_t *row = cur + (size_t)c * SS;
        for (int s = 0; s <= ps; ++s) {
          int64_t w = row[s];
          if (!w) continue;
          int up = c + 1;
          if (up <= nc) {
            int t = s + up;
            if (t <= ns) nxt[(size_t)up * SS + t] += w;
          }
          int dn = c - 1;
          if (dn >= 1) {
            int t = s + dn;
            if (t <= ns) nxt[(size_t)dn * SS + t] += w;
          }
        }
      }

      int64_t *tmp = cur;
      cur = nxt;
      nxt = tmp;

      size_t off = ((size_t)lev * BS + bot) * SS;
      for (int s = 0; s <= ns; ++s) {
        int64_t sum = 0;
        for (int c = 1; c <= nc; ++c) sum += cur[(size_t)c * SS + s];
        tableWays[off + s] = sum;
      }
    }
  }
  free(cur);
  free(nxt);

  for (int h = 0; h <= MAXH; ++h) {
    for (int b = 0; b <= MAXM; ++b) {
      size_t off = ((size_t)h * BS + b) * SS;
      int64_t run = 0;
      for (int s = 0; s <= MAXS; ++s) {
        run += tableWays[off + s];
        tableWays[off + s] = run;
      }
    }
  }
}

struct FastInput {
  static const int SZ = 1 << 16;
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

static const size_t OUTSZ = 1u << 20;
static char outbuf[OUTSZ];
static size_t outpos = 0;

static inline void writeLong(int64_t v) {
  char tmp[24];
  int n = 0;
  do {
    tmp[n++] = char('0' + (v % 10));
    v /= 10;
  } while (v);
  if (outpos + (size_t)n + 1 > OUTSZ) {
    fwrite(outbuf, 1, outpos, stdout);
    outpos = 0;
  }
  while (n) outbuf[outpos++] = tmp[--n];
  outbuf[outpos++] = '\n';
}

int main() {
  precompute();
  FastInput in;
  int t = in.nextInt();
  for (int k = 0; k < t; ++k) {
    int N = in.nextInt();
    int H = in.nextInt();
    int M = in.nextInt();
    int lim = N < MAXS ? N : MAXS;
    if (lim < 0) lim = 0;
    int h = H > MAXH ? MAXH : H;
    int m = M > MAXM ? MAXM : M;
    if (h < 0) h = 0;
    if (m < 0) m = 0;
    writeLong(tableWays[((size_t)h * BS + m) * SS + lim]);
  }
  fwrite(outbuf, 1, outpos, stdout);
  return 0;
}

#include <cstdio>

static const int MAX_B = 1000000;
static const long long MOD = 1000000007LL;
static const int BUF_SZ = 1 << 16;

static int spf[MAX_B + 1];
static int primes[8];
static int exps[8];
static long long acc;

static char ibuf[BUF_SZ];
static int ipos = 0;
static int ilen = 0;

static char obuf[BUF_SZ];
static int opos = 0;

static inline int next_char() {
  if (ipos >= ilen) {
    ilen = (int)std::fread(ibuf, 1, BUF_SZ, stdin);
    ipos = 0;
    if (ilen == 0) {
      return -1;
    }
  }
  return (unsigned char)ibuf[ipos++];
}

static inline int read_int() {
  int c = next_char();
  while (c >= 0 && c <= ' ') {
    c = next_char();
  }
  if (c < 0) {
    return 0;
  }
  int val = 0;
  while (c > ' ') {
    val = val * 10 + (c - '0');
    c = next_char();
  }
  return val;
}

static inline void flush_out() {
  if (opos > 0) {
    std::fwrite(obuf, 1, (size_t)opos, stdout);
    opos = 0;
  }
}

static inline void write_int(int val) {
  if (opos > BUF_SZ - 16) {
    flush_out();
  }
  if (val == 0) {
    obuf[opos++] = '0';
    obuf[opos++] = '\n';
    return;
  }
  char tmp[16];
  int len = 0;
  while (val > 0) {
    tmp[len++] = (char)('0' + (val % 10));
    val /= 10;
  }
  while (len > 0) {
    obuf[opos++] = tmp[--len];
  }
  obuf[opos++] = '\n';
}

static void build_spf() {
  for (int i = 2; i <= MAX_B; ++i) {
    if (spf[i] == 0) {
      spf[i] = i;
      if ((long long)i * i <= MAX_B) {
        for (int j = i * i; j <= MAX_B; j += i) {
          if (spf[j] == 0) {
            spf[j] = i;
          }
        }
      }
    }
  }
}

static void dfs_prefix(int idx, unsigned int q, long long weight) {
  if (idx == 0) {
    unsigned int p = (unsigned int)primes[0];
    int e = exps[0];
    acc += weight * ((long long)q * (q + 1));
    long long nw = weight * (1 - (int)p);
    if (p == 2) {
      for (int c = 1; c <= e; ++c) {
        q >>= 1;
        if (q == 0) {
          break;
        }
        acc += nw * ((long long)q * (q + 1));
      }
    } else {
      for (int c = 1; c <= e; ++c) {
        q /= p;
        if (q == 0) {
          break;
        }
        acc += nw * ((long long)q * (q + 1));
      }
    }
    return;
  }
  unsigned int p = (unsigned int)primes[idx];
  int e = exps[idx];
  dfs_prefix(idx - 1, q, weight);
  long long nw = weight * (1 - (int)p);
  for (int c = 1; c <= e; ++c) {
    q /= p;
    if (q == 0) {
      break;
    }
    dfs_prefix(idx - 1, q, nw);
  }
}

static void dfs_suffix(int idx, unsigned int q, long long weight, unsigned int u) {
  if (idx == 0) {
    unsigned int p = (unsigned int)primes[0];
    int e = exps[0];
    acc += weight * ((long long)q * (2LL * u - q - 1));
    long long nw = weight * (1 - (int)p);
    if (p == 2) {
      for (int c = 1; c <= e; ++c) {
        q >>= 1;
        if (q == 0) {
          break;
        }
        u >>= 1;
        acc += nw * ((long long)q * (2LL * u - q - 1));
      }
    } else {
      for (int c = 1; c <= e; ++c) {
        q /= p;
        if (q == 0) {
          break;
        }
        u /= p;
        acc += nw * ((long long)q * (2LL * u - q - 1));
      }
    }
    return;
  }
  unsigned int p = (unsigned int)primes[idx];
  int e = exps[idx];
  dfs_suffix(idx - 1, q, weight, u);
  long long nw = weight * (1 - (int)p);
  for (int c = 1; c <= e; ++c) {
    q /= p;
    if (q == 0) {
      break;
    }
    u /= p;
    dfs_suffix(idx - 1, q, nw, u);
  }
}

static int solve_query(int a, int b) {
  if (a == b) {
    return b;
  }
  int x = b;
  int k = 0;
  int low_len = a - 1;
  int high_len = b - a;
  if (high_len < low_len) {
    while (x > 1) {
      int p = spf[x];
      int c = 1;
      x /= p;
      while (x % p == 0) {
        x /= p;
        ++c;
      }
      primes[k] = p;
      exps[k] = c;
      ++k;
    }
    acc = 0;
    dfs_suffix(k - 1, (unsigned int)high_len, 1, (unsigned int)b);
    return (int)((((acc >> 1) + 1) % MOD) * b % MOD);
  }
  long long h = 1;
  while (x > 1) {
    int p = spf[x];
    int c = 1;
    x /= p;
    long long term = (long long)p * (p - 1);
    long long hp = 1 + term;
    while (x % p == 0) {
      x /= p;
      ++c;
      term *= (long long)p * p;
      hp += term;
    }
    primes[k] = p;
    exps[k] = c;
    ++k;
    h *= hp;
  }
  long long total = (h + 1) >> 1;
  if (a == 1) {
    return (int)((total % MOD) * b % MOD);
  }
  acc = 0;
  dfs_prefix(k - 1, (unsigned int)low_len, 1);
  return (int)(((total - (acc >> 1)) % MOD) * b % MOD);
}

int main() {
  build_spf();
  int t = read_int();
  for (int i = 0; i < t; ++i) {
    int a = read_int();
    int b = read_int();
    write_int(solve_query(a, b));
  }
  flush_out();
  return 0;
}

#include <cstdio>
#include <cstring>
#include <stdint.h>

typedef int64_t i64;

static const int IN_CAP = 1 << 16;
static const int OUT_CAP = 1 << 16;
static const int MAX_N = 105;
static const int MAX_T = 105;

static char in_buf[IN_CAP];
static int in_pos = 0;
static int in_len = 0;

static char out_buf[OUT_CAP];
static int out_pos = 0;

static i64 va[MAX_N], vb[MAX_N];
static int ta[MAX_N], tb[MAX_N];
static int cntA[MAX_T], cntB[MAX_T];
static int occA[MAX_N], occB[MAX_N];
static int posA[MAX_T][MAX_N], posB[MAX_T][MAX_N];
static i64 prefA[MAX_T][MAX_N], prefB[MAX_T][MAX_N];
static i64 dp[MAX_N][MAX_N];

static inline int next_byte() {
  if (in_pos >= in_len) {
    in_len = static_cast<int>(std::fread(in_buf, 1, IN_CAP, stdin));
    in_pos = 0;
    if (in_len <= 0) return -1;
  }
  return static_cast<unsigned char>(in_buf[in_pos++]);
}

static bool read_i64(i64 &out) {
  int c = next_byte();
  while (c != -1 && (c < '0' || c > '9')) c = next_byte();
  if (c == -1) return false;
  i64 val = 0;
  while (c >= '0' && c <= '9') {
    val = val * 10 + (c - '0');
    c = next_byte();
  }
  out = val;
  return true;
}

static void flush_out() {
  if (out_pos > 0) {
    std::fwrite(out_buf, 1, static_cast<std::size_t>(out_pos), stdout);
    out_pos = 0;
  }
}

static inline void put_char(char ch) {
  if (out_pos >= OUT_CAP) flush_out();
  out_buf[out_pos++] = ch;
}

static void write_i64(i64 val) {
  char tmp[32];
  int len = 0;
  if (val == 0) {
    put_char('0');
    return;
  }
  while (val > 0) {
    tmp[len++] = static_cast<char>('0' + (val % 10));
    val /= 10;
  }
  while (len > 0) put_char(tmp[--len]);
}

static void write_case(int tc, i64 ans) {
  if (out_pos > OUT_CAP - 48) flush_out();
  const char prefix[] = "Case #";
  for (int i = 0; i < 6; ++i) out_buf[out_pos++] = prefix[i];
  write_i64(static_cast<i64>(tc));
  out_buf[out_pos++] = ':';
  out_buf[out_pos++] = ' ';
  write_i64(ans);
  out_buf[out_pos++] = '\n';
}

static int read_runs(int raw_len, i64 *vals, int *types) {
  int n = 0;
  for (int i = 0; i < raw_len; ++i) {
    i64 cnt = 0, ty = 0;
    if (!read_i64(cnt) || !read_i64(ty)) break;
    int t = static_cast<int>(ty);
    if (n > 0 && types[n - 1] == t) {
      vals[n - 1] += cnt;
    } else {
      vals[n] = cnt;
      types[n] = t;
      ++n;
    }
  }
  return n;
}

static i64 solve_case(int n, int m) {
  std::memset(cntA, 0, sizeof(cntA));
  std::memset(cntB, 0, sizeof(cntB));
  for (int i = 0; i < n; ++i) {
    int t = ta[i];
    int k = cntA[t];
    occA[i] = k;
    posA[t][k] = i;
    if (k == 0) prefA[t][0] = 0;
    prefA[t][k + 1] = prefA[t][k] + va[i];
    cntA[t] = k + 1;
  }
  for (int j = 0; j < m; ++j) {
    int t = tb[j];
    int k = cntB[t];
    occB[j] = k;
    posB[t][k] = j;
    if (k == 0) prefB[t][0] = 0;
    prefB[t][k + 1] = prefB[t][k] + vb[j];
    cntB[t] = k + 1;
  }
  for (int j = 0; j <= m; ++j) dp[n][j] = 0;
  for (int i = 0; i <= n; ++i) dp[i][m] = 0;
  for (int i = n - 1; i >= 0; --i) {
    int t = ta[i];
    int ia = occA[i];
    int na = cntA[t];
    int nb = cntB[t];
    const i64 *pa = prefA[t];
    const int *psa = posA[t];
    const i64 *pb = prefB[t];
    const int *psb = posB[t];
    i64 baseA = pa[ia];
    for (int j = m - 1; j >= 0; --j) {
      i64 best = dp[i + 1][j];
      if (dp[i][j + 1] > best) best = dp[i][j + 1];
      if (tb[j] == t) {
        int xa = ia;
        int xb = occB[j];
        i64 baseB = pb[xb];
        while (xa < na && xb < nb) {
          i64 sa = pa[xa + 1] - baseA;
          i64 sb = pb[xb + 1] - baseB;
          i64 take = (sa < sb) ? sa : sb;
          i64 cand = take + dp[psa[xa] + 1][psb[xb] + 1];
          if (cand > best) best = cand;
          if (sa < sb) {
            ++xa;
          } else if (sb < sa) {
            ++xb;
          } else {
            break;
          }
        }
      }
      dp[i][j] = best;
    }
  }
  return dp[0][0];
}

int main() {
  i64 t_raw = 0;
  if (!read_i64(t_raw)) return 0;
  int t_count = static_cast<int>(t_raw);
  for (int tc = 1; tc <= t_count; ++tc) {
    i64 n_raw = 0, m_raw = 0;
    if (!read_i64(n_raw) || !read_i64(m_raw)) break;
    int n = read_runs(static_cast<int>(n_raw), va, ta);
    int m = read_runs(static_cast<int>(m_raw), vb, tb);
    write_case(tc, solve_case(n, m));
  }
  flush_out();
  return 0;
}

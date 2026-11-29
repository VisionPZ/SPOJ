#include <cstdio>
#include <cstring>
#include <cctype>

static const int MAXV = 1000;
static const int MAXD = 10;
static const int MAXSUM = MAXD * MAXV;
static const int BUFSIZE = 1 << 18;

static unsigned char composite[MAXSUM + 1];
static int lowBound, highBound, degree, seqLen;
static int chosen[MAXV + 1];
static unsigned char used[MAXV + 1];
static int pref[MAXD + 2];

static char inbuf[BUFSIZE];
static int inLen, inPos;
static char outbuf[BUFSIZE];
static int outLen;

static void flushOut() {
  if (outLen) {
    fwrite(outbuf, 1, outLen, stdout);
    outLen = 0;
  }
}

static void putChar(char c) {
  if (outLen == BUFSIZE) flushOut();
  outbuf[outLen++] = c;
}

static void putInt(int v) {
  char tmp[12];
  int n = 0;
  if (v == 0) {
    putChar('0');
    return;
  }
  while (v > 0) {
    tmp[n++] = char('0' + v % 10);
    v /= 10;
  }
  while (n > 0) putChar(tmp[--n]);
}

static int nextInt() {
  while (inPos < inLen) {
    unsigned char c = (unsigned char)inbuf[inPos];
    if (c >= '0' && c <= '9') break;
    inPos++;
  }
  if (inPos >= inLen) return 0;
  int value = 0;
  while (inPos < inLen) {
    unsigned char c = (unsigned char)inbuf[inPos];
    if (c < '0' || c > '9') break;
    value = value * 10 + (c - '0');
    inPos++;
  }
  return value;
}

static bool searchSeq(int pos) {
  if (pos == seqLen) return true;
  int depth = degree - 1;
  if (depth > pos) depth = pos;
  for (int v = lowBound; v <= highBound; ++v) {
    if (used[v]) continue;
    bool ok = true;
    for (int k = 1; k <= depth; ++k) {
      if (!composite[pref[k] + v]) {
        ok = false;
        break;
      }
    }
    if (!ok) continue;
    int oldPref[MAXD + 2];
    memcpy(oldPref, pref, sizeof(pref));
    chosen[pos] = v;
    used[v] = 1;
    for (int k = depth + 1; k >= 2; --k) pref[k] = pref[k - 1] + v;
    pref[1] = v;
    if (searchSeq(pos + 1)) return true;
    memcpy(pref, oldPref, sizeof(pref));
    used[v] = 0;
  }
  return false;
}

int main() {
  memset(composite, 0, sizeof(composite));
  composite[0] = 1;
  composite[1] = 1;
  for (int p = 2; p <= MAXSUM; ++p) {
    if (!composite[p]) {
      int step = p;
      long long m = 1LL * p * p;
      while (m <= MAXSUM) {
        composite[(int)m] = 1;
        m += step;
      }
    }
  }

  inLen = (int)fread(inbuf, 1, BUFSIZE, stdin);
  inPos = 0;

  while (true) {
    int a = nextInt();
    int b = nextInt();
    int c = nextInt();
    if (a == 0 && b == 0 && c == 0) break;
    lowBound = a;
    highBound = b;
    degree = c;
    seqLen = b - a + 1;
    if (seqLen < 0) seqLen = 0;
    memset(used, 0, sizeof(used));
    memset(pref, 0, sizeof(pref));
    if (searchSeq(0)) {
      for (int i = 0; i < seqLen; ++i) {
        if (i) putChar(',');
        putInt(chosen[i]);
      }
      putChar('\n');
    } else {
      static const char fail[] = "No anti-prime sequence exists.\n";
      for (int i = 0; fail[i]; ++i) putChar(fail[i]);
    }
  }
  flushOut();
  return 0;
}

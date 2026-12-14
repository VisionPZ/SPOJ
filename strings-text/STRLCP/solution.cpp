#include <cstdio>
#include <cstdint>
#include <cstring>

static const int MAXN = 300005;
static const uint64_t MOD = (1ULL << 61) - 1;
static const uint64_t BASE = 1000003ULL;

static inline uint64_t mulMod(uint64_t a, uint64_t b) {
  __uint128_t product = static_cast<__uint128_t>(a) * b;
  uint64_t low = static_cast<uint64_t>(product) & MOD;
  uint64_t high = static_cast<uint64_t>(product >> 61);
  uint64_t result = low + high;
  if (result >= MOD) result -= MOD;
  return result;
}

static inline uint64_t addMod(uint64_t a, uint64_t b) {
  uint64_t result = a + b;
  if (result >= MOD) result -= MOD;
  return result;
}

static inline uint64_t subMod(uint64_t a, uint64_t b) {
  return a >= b ? a - b : a + MOD - b;
}

static uint64_t powb[MAXN];
static int powReady = 0;

static void ensurePow(int n) {
  if (powReady == 0) {
    powb[0] = 1;
    powReady = 1;
  }
  while (powReady <= n) {
    powb[powReady] = mulMod(powb[powReady - 1], BASE);
    ++powReady;
  }
}

struct Node {
  int left, right, size;
  uint64_t hash;
  uint32_t prio;
  unsigned char ch;
};

static Node nodes[MAXN];
static int nodeCount;
static uint32_t rngState = 2463534242u;

static inline uint32_t nextPriority() {
  rngState ^= rngState << 13;
  rngState ^= rngState >> 17;
  rngState ^= rngState << 5;
  return rngState;
}

static inline int nodeSize(int t) { return t ? nodes[t].size : 0; }
static inline uint64_t nodeHash(int t) { return t ? nodes[t].hash : 0ULL; }

static inline void pull(int t) {
  int l = nodes[t].left;
  int r = nodes[t].right;
  int rs = nodeSize(r);
  nodes[t].size = nodeSize(l) + rs + 1;
  uint64_t value = mulMod(nodeHash(l), powb[rs + 1]);
  value = addMod(value, mulMod(nodes[t].ch, powb[rs]));
  nodes[t].hash = addMod(value, nodeHash(r));
}

static int makeNode(unsigned char c) {
  ++nodeCount;
  nodes[nodeCount].left = 0;
  nodes[nodeCount].right = 0;
  nodes[nodeCount].size = 1;
  nodes[nodeCount].hash = c;
  nodes[nodeCount].prio = nextPriority();
  nodes[nodeCount].ch = c;
  return nodeCount;
}

static int mergeTreap(int a, int b) {
  if (!a) return b;
  if (!b) return a;
  if (nodes[a].prio > nodes[b].prio) {
    nodes[a].right = mergeTreap(nodes[a].right, b);
    pull(a);
    return a;
  }
  nodes[b].left = mergeTreap(a, nodes[b].left);
  pull(b);
  return b;
}

static void splitTreap(int t, int k, int &a, int &b) {
  if (!t) {
    a = 0;
    b = 0;
    return;
  }
  int l = nodes[t].left;
  int ls = nodeSize(l);
  if (ls < k) {
    a = t;
    splitTreap(nodes[t].right, k - ls - 1, nodes[t].right, b);
    pull(t);
  } else {
    b = t;
    splitTreap(l, k, a, nodes[t].left);
    pull(t);
  }
}

static int rootNode;
static int totalLen;

static uint64_t prefixHash(int k) {
  uint64_t acc = 0;
  int t = rootNode;
  while (k > 0 && t) {
    int l = nodes[t].left;
    int ls = nodeSize(l);
    if (k <= ls) {
      t = l;
    } else {
      acc = addMod(mulMod(acc, powb[ls]), nodeHash(l));
      acc = addMod(mulMod(acc, BASE), nodes[t].ch);
      k -= ls + 1;
      t = nodes[t].right;
    }
  }
  return acc;
}

static inline bool equalPrefix(int i, int j, int len, uint64_t pi, uint64_t pj) {
  return subMod(prefixHash(i + len - 1), mulMod(pi, powb[len])) ==
         subMod(prefixHash(j + len - 1), mulMod(pj, powb[len]));
}

static int lcpQuery(int i, int j) {
  int lenI = totalLen - i + 1;
  int lenJ = totalLen - j + 1;
  int maxLen = lenI < lenJ ? lenI : lenJ;
  if (i == j) return maxLen;
  uint64_t pi = prefixHash(i - 1);
  uint64_t pj = prefixHash(j - 1);
  if (equalPrefix(i, j, maxLen, pi, pj)) return maxLen;
  int hi = maxLen - 1;
  int lo = 0;
  int probe = 1;
  while (probe <= hi && probe <= 16) {
    if (!equalPrefix(i, j, probe, pi, pj)) {
      hi = probe - 1;
      break;
    }
    lo = probe;
    probe <<= 1;
  }
  while (lo < hi) {
    int mid = (lo + hi + 1) >> 1;
    if (equalPrefix(i, j, mid, pi, pj)) {
      lo = mid;
    } else {
      hi = mid - 1;
    }
  }
  return lo;
}

static char inBuf[1 << 16];
static int inLen;
static int inPos;

static inline int nextChar() {
  if (inPos == inLen) {
    inLen = static_cast<int>(fread(inBuf, 1, sizeof(inBuf), stdin));
    inPos = 0;
    if (inLen == 0) return -1;
  }
  return static_cast<unsigned char>(inBuf[inPos++]);
}

static bool readInt(int &value) {
  int c = nextChar();
  while (c != -1 && (c < '0' || c > '9') && c != '-') c = nextChar();
  if (c == -1) return false;
  bool negative = false;
  if (c == '-') {
    negative = true;
    c = nextChar();
  }
  int result = 0;
  while (c >= '0' && c <= '9') {
    result = result * 10 + (c - '0');
    c = nextChar();
  }
  value = negative ? -result : result;
  return true;
}

static bool readToken(char *out) {
  int c = nextChar();
  while (c == ' ' || c == '\n' || c == '\r' || c == '\t') c = nextChar();
  if (c == -1) return false;
  int k = 0;
  while (c != -1 && c != ' ' && c != '\n' && c != '\r' && c != '\t') {
    out[k++] = static_cast<char>(c);
    c = nextChar();
  }
  out[k] = 0;
  return true;
}

static char outBuf[1 << 16];
static int outLen;

static void flushOut() {
  if (outLen > 0) {
    fwrite(outBuf, 1, outLen, stdout);
    outLen = 0;
  }
}

static void writeInt(int value) {
  if (outLen > (1 << 16) - 16) flushOut();
  char tmp[12];
  int k = 0;
  if (value == 0) tmp[k++] = '0';
  while (value > 0) {
    tmp[k++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (k > 0) outBuf[outLen++] = tmp[--k];
  outBuf[outLen++] = '\n';
}

int main() {
  ensurePow(1);
  int testCount;
  if (!readInt(testCount)) return 0;
  static char strBuf[MAXN];
  static char token[16];
  while (testCount-- > 0) {
    if (!readToken(strBuf)) return 0;
    int len = static_cast<int>(strlen(strBuf));
    ensurePow(len + 2);
    nodeCount = 0;
    rootNode = 0;
    for (int k = 0; k < len; k++) {
      rootNode = mergeTreap(rootNode, makeNode(static_cast<unsigned char>(strBuf[k])));
    }
    totalLen = len;
    int queryCount;
    if (!readInt(queryCount)) return 0;
    ensurePow(len + queryCount + 2);
    while (queryCount-- > 0) {
      if (!readToken(token)) return 0;
      char op = token[0];
      if (op == 'Q') {
        int i, j;
        if (!readInt(i) || !readInt(j)) return 0;
        writeInt(lcpQuery(i, j));
      } else if (op == 'R') {
        int i;
        if (!readInt(i) || !readToken(token)) return 0;
        int a, b, c;
        splitTreap(rootNode, i - 1, a, b);
        splitTreap(b, 1, b, c);
        nodes[b].ch = static_cast<unsigned char>(token[0]);
        nodes[b].hash = nodes[b].ch;
        nodes[b].left = 0;
        nodes[b].right = 0;
        nodes[b].size = 1;
        rootNode = mergeTreap(a, mergeTreap(b, c));
      } else if (op == 'I') {
        int i;
        if (!readInt(i) || !readToken(token)) return 0;
        int a, b;
        splitTreap(rootNode, i, a, b);
        rootNode = mergeTreap(mergeTreap(a, makeNode(static_cast<unsigned char>(token[0]))), b);
        ++totalLen;
      }
    }
  }
  flushOut();
  return 0;
}

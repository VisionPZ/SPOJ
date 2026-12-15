#include <cstdio>
#include <algorithm>

static const int MAXN = 100005;
static const int NEG = -2000000000;

static int lc[MAXN], rc[MAXN], par[MAXN], val[MAXN], lazyAdd[MAXN], sz[MAXN], mx[MAXN];
static int path[MAXN];
static std::pair<int, int> items[MAXN];
static int root;

static char inBuf[1 << 16];
static int inLen, inPos;

static bool readInt(int &out) {
  int c = 0;
  while (true) {
    if (inPos >= inLen) {
      inLen = (int)std::fread(inBuf, 1, sizeof(inBuf), stdin);
      inPos = 0;
      if (inLen <= 0) return false;
    }
    c = (unsigned char)inBuf[inPos];
    if (c > ' ') break;
    inPos++;
  }
  int sign = 1;
  if (c == '-') {
    sign = -1;
    inPos++;
  }
  long long value = 0;
  while (true) {
    if (inPos >= inLen) {
      inLen = (int)std::fread(inBuf, 1, sizeof(inBuf), stdin);
      inPos = 0;
      if (inLen <= 0) break;
    }
    c = (unsigned char)inBuf[inPos];
    if (c < '0' || c > '9') break;
    value = value * 10 + (c - '0');
    inPos++;
  }
  out = (int)(sign * value);
  return true;
}

static inline void apply(int x, int d) {
  if (!x) return;
  val[x] += d;
  mx[x] += d;
  lazyAdd[x] += d;
}

static inline void push(int x) {
  int d = lazyAdd[x];
  if (d) {
    apply(lc[x], d);
    apply(rc[x], d);
    lazyAdd[x] = 0;
  }
}

static inline void pull(int x) {
  sz[x] = 1 + sz[lc[x]] + sz[rc[x]];
  int best = val[x];
  if (mx[lc[x]] > best) best = mx[lc[x]];
  if (mx[rc[x]] > best) best = mx[rc[x]];
  mx[x] = best;
}

static void rotate(int x) {
  int y = par[x];
  int z = par[y];
  if (lc[y] == x) {
    int b = rc[x];
    rc[x] = y;
    lc[y] = b;
    if (b) par[b] = y;
  } else {
    int b = lc[x];
    lc[x] = y;
    rc[y] = b;
    if (b) par[b] = y;
  }
  par[y] = x;
  par[x] = z;
  if (z) {
    if (lc[z] == y) lc[z] = x;
    else rc[z] = x;
  }
  pull(y);
  pull(x);
}

static void splay(int x) {
  int top = 0;
  for (int y = x; y; y = par[y]) path[top++] = y;
  while (top) push(path[--top]);
  while (par[x]) {
    int y = par[x];
    int z = par[y];
    if (z) rotate((lc[z] == y) == (lc[y] == x) ? y : x);
    rotate(x);
  }
  root = x;
}

static int join(int a, int b) {
  if (!a) return b;
  if (!b) return a;
  int x = a;
  while (true) {
    push(x);
    if (!rc[x]) break;
    x = rc[x];
  }
  splay(x);
  rc[x] = b;
  par[b] = x;
  pull(x);
  return x;
}

static void split(int k, int &a, int &b) {
  if (k <= 0) {
    a = 0;
    b = root;
    if (b) par[b] = 0;
    return;
  }
  if (k >= sz[root]) {
    a = root;
    b = 0;
    return;
  }
  int x = root;
  while (true) {
    push(x);
    int leftSize = sz[lc[x]];
    if (k < leftSize) {
      x = lc[x];
    } else if (k == leftSize) {
      break;
    } else {
      k -= leftSize + 1;
      x = rc[x];
    }
  }
  splay(x);
  a = lc[x];
  b = x;
  lc[x] = 0;
  if (a) par[a] = 0;
  pull(x);
}

static int lowerBound(int key) {
  int cur = root;
  int acc = 0;
  while (cur) {
    push(cur);
    int left = lc[cur];
    if (mx[left] >= key) {
      cur = left;
    } else if (val[cur] >= key) {
      return acc + sz[left];
    } else {
      acc += sz[left] + 1;
      cur = rc[cur];
    }
  }
  return acc;
}

static int build(int lo, int hi) {
  if (lo >= hi) return 0;
  int mid = (lo + hi) >> 1;
  int id = items[mid].second;
  val[id] = items[mid].first;
  lazyAdd[id] = 0;
  sz[id] = 1;
  lc[id] = build(lo, mid);
  rc[id] = build(mid + 1, hi);
  if (lc[id]) par[lc[id]] = id;
  if (rc[id]) par[rc[id]] = id;
  par[id] = 0;
  pull(id);
  return id;
}

int main() {
  mx[0] = NEG;
  val[0] = NEG;
  int n, q;
  while (true) {
    if (!readInt(n)) break;
    if (!readInt(q)) break;
    for (int i = 0; i < n; i++) {
      int v;
      if (!readInt(v)) return 0;
      items[i] = std::make_pair(v, i + 1);
    }
    std::sort(items, items + n);
    root = build(0, n);
    for (int qi = 0; qi < q; qi++) {
      int type, x;
      if (!readInt(type)) return 0;
      if (!readInt(x)) return 0;
      if (type == 1) {
        int node = x;
        splay(node);
        int newValue = val[node] + 1;
        int left = lc[node];
        int right = rc[node];
        lc[node] = 0;
        rc[node] = 0;
        if (left) par[left] = 0;
        if (right) par[right] = 0;
        val[node] = newValue;
        lazyAdd[node] = 0;
        pull(node);
        root = join(left, right);
        int pos = lowerBound(newValue + 1);
        int a, b;
        split(pos, a, b);
        root = join(join(a, node), b);
      } else if (type == 2) {
        int pos = lowerBound(x);
        std::printf("%d\n", n - pos);
      } else {
        int pos = lowerBound(x);
        int a, b;
        split(pos, a, b);
        apply(b, -1);
        root = join(a, b);
      }
    }
  }
  return 0;
}

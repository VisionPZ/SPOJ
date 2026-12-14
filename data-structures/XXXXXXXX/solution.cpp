#include <algorithm>
#include <cstdio>
#include <iterator>
#include <map>
#include <set>
#include <vector>

static const int MAXN = 50005;
static const int MAXQ = 100005;

static int n;
static int q;
static int a[MAXN];
static int initialA[MAXN];
static int nxt[MAXN];
static std::map<int, std::set<int>> positions;
static std::vector<int> possible[MAXN];
static std::vector<int> coord[MAXN];
static std::vector<long long> fen[MAXN];
static long long totalSum[MAXN];
static bool building = true;

struct Op {
  char type;
  int x;
  int y;
};

static Op ops[MAXQ];

static void bitAdd(int p, int v, long long delta) {
  for (int i = p; i <= n; i += i & -i) {
    int idx = int(std::lower_bound(coord[i].begin(), coord[i].end(), v) -
                  coord[i].begin()) + 1;
    for (int j = idx; j < int(fen[i].size()); j += j & -j) {
      fen[i][j] += delta;
    }
    totalSum[i] += delta;
  }
}

static long long bitSum(int p, int threshold) {
  long long result = 0;
  for (int i = p; i > 0; i -= i & -i) {
    int idx = int(std::upper_bound(coord[i].begin(), coord[i].end(), threshold) -
                  coord[i].begin());
    long long prefix = 0;
    for (int j = idx; j > 0; j -= j & -j) {
      prefix += fen[i][j];
    }
    result += totalSum[i] - prefix;
  }
  return result;
}

static void changeNext(int p, int v) {
  if (building) {
    if (nxt[p] != v) {
      nxt[p] = v;
      possible[p].push_back(v);
    }
  } else if (nxt[p] != v) {
    bitAdd(p, nxt[p], -(long long)a[p]);
    nxt[p] = v;
    bitAdd(p, nxt[p], a[p]);
  }
}

static void changeValue(int x, int y) {
  if (building) {
    a[x] = y;
  } else if (a[x] != y) {
    bitAdd(x, nxt[x], -(long long)a[x]);
    a[x] = y;
    bitAdd(x, nxt[x], a[x]);
  }
}

static void updateValue(int x, int y) {
  int old = a[x];
  auto it = positions.find(old);
  std::set<int>& source = it->second;
  auto si = source.find(x);
  int p = 0;
  int nx = n + 1;
  if (si != source.begin()) p = *std::prev(si);
  auto sn = std::next(si);
  if (sn != source.end()) nx = *sn;
  source.erase(si);
  if (source.empty()) positions.erase(it);
  if (p) changeNext(p, nx);
  std::set<int>& target = positions[y];
  auto ins = target.insert(x).first;
  int qq = 0;
  int m = n + 1;
  if (ins != target.begin()) qq = *std::prev(ins);
  auto tn = std::next(ins);
  if (tn != target.end()) m = *tn;
  if (qq) changeNext(qq, x);
  changeNext(x, m);
  changeValue(x, y);
}

static void buildChains() {
  positions.clear();
  for (int i = 1; i <= n; i++) {
    nxt[i] = n + 1;
    positions[a[i]].insert(i);
  }
  for (auto& entry : positions) {
    int prev = 0;
    for (int p : entry.second) {
      if (prev) nxt[prev] = p;
      prev = p;
    }
  }
}

int main() {
  if (std::scanf("%d", &n) != 1) return 0;
  for (int i = 1; i <= n; i++) {
    if (std::scanf("%d", &a[i]) != 1) return 0;
    initialA[i] = a[i];
  }
  buildChains();
  if (std::scanf("%d", &q) != 1) return 0;
  for (int i = 0; i < q; i++) {
    if (std::scanf(" %c %d %d", &ops[i].type, &ops[i].x, &ops[i].y) != 3) return 0;
  }
  for (int i = 1; i <= n; i++) possible[i].push_back(nxt[i]);
  for (int i = 0; i < q; i++) {
    if (ops[i].type == 'U') updateValue(ops[i].x, ops[i].y);
  }
  for (int p = 1; p <= n; p++) {
    for (int v : possible[p]) {
      for (int i = p; i <= n; i += i & -i) coord[i].push_back(v);
    }
  }
  for (int i = 1; i <= n; i++) {
    std::sort(coord[i].begin(), coord[i].end());
    coord[i].erase(std::unique(coord[i].begin(), coord[i].end()), coord[i].end());
    fen[i].assign(coord[i].size() + 1, 0);
  }
  building = false;
  for (int i = 1; i <= n; i++) a[i] = initialA[i];
  buildChains();
  for (int i = 1; i <= n; i++) bitAdd(i, nxt[i], a[i]);
  for (int i = 0; i < q; i++) {
    if (ops[i].type == 'U') {
      updateValue(ops[i].x, ops[i].y);
    } else {
      int l = ops[i].x;
      int r = ops[i].y;
      if (l > r) std::swap(l, r);
      std::printf("%lld\n", bitSum(r, r) - bitSum(l - 1, r));
    }
  }
  return 0;
}

#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <string>

using namespace std;

static void appendInt(string &out, int value) {
  char tmp[16];
  int len = 0;
  while (value > 0) {
    tmp[len++] = char('0' + value % 10);
    value /= 10;
  }
  if (len == 0) out.push_back('0');
  while (len > 0) out.push_back(tmp[--len]);
}

struct Case {
  int order;
  int start;
  int count;
};

struct Slot {
  int rank;
  int globalIndex;
};

int main() {
  static char chunk[1 << 20];
  string data;
  size_t got;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) data.append(chunk, got);

  size_t pos = 0;
  const size_t total = data.size();
  auto nextInt = [&]() -> int {
    while (pos < total && (data[pos] < '0' || data[pos] > '9')) ++pos;
    int v = 0;
    while (pos < total && data[pos] >= '0' && data[pos] <= '9') {
      v = v * 10 + (data[pos] - '0');
      ++pos;
    }
    return v;
  };

  int cases = nextInt();
  vector<Case> list(cases);
  vector<int> queries;
  int maxOrder = 1;
  for (int i = 0; i < cases; ++i) {
    int n = nextInt();
    int m = nextInt();
    list[i].order = n;
    list[i].start = int(queries.size());
    list[i].count = m;
    if (n > maxOrder) maxOrder = n;
    for (int j = 0; j < m; ++j) queries.push_back(nextInt());
  }

  vector<uint16_t> fnum, fden;
  fnum.reserve(size_t(maxOrder) * 3);
  fden.reserve(size_t(maxOrder) * 3);
  fnum.push_back(0);
  fden.push_back(1);
  int pn = 0, pd = 1;
  int cn = 1, cd = maxOrder;
  while (cn <= maxOrder) {
    fnum.push_back(uint16_t(cn));
    fden.push_back(uint16_t(cd));
    int k = (maxOrder + pd) / cd;
    int nn = k * cn - pn;
    int nd = k * cd - pd;
    pn = cn; pd = cd; cn = nn; cd = nd;
  }

  const int qtotal = int(queries.size());
  vector<uint16_t> ansNum(qtotal), ansDen(qtotal);
  vector<Slot> pending;

  for (int i = 0; i < cases; ++i) {
    int n = list[i].order;
    int qcount = list[i].count;
    int qstart = list[i].start;
    pending.clear();
    pending.reserve(qcount);
    for (int j = 0; j < qcount; ++j)
      pending.push_back(Slot{queries[qstart + j], qstart + j});
    sort(pending.begin(), pending.end(),
         [](const Slot &a, const Slot &b) { return a.rank < b.rank; });

    size_t next = 0;
    if (n == maxOrder) {
      while (next < pending.size()) {
        int idx = pending[next].rank - 1;
        ansNum[pending[next].globalIndex] = fnum[idx];
        ansDen[pending[next].globalIndex] = fden[idx];
        ++next;
      }
    } else {
      int rank = 0;
      for (size_t p = 0; p < fden.size() && next < pending.size(); ++p) {
        if (fden[p] <= n) {
          ++rank;
          while (next < pending.size() && pending[next].rank == rank) {
            ansNum[pending[next].globalIndex] = fnum[p];
            ansDen[pending[next].globalIndex] = fden[p];
            ++next;
          }
        }
      }
    }
  }

  string out;
  out.reserve(size_t(qtotal) * 8 + 16);
  for (int i = 0; i < qtotal; ++i) {
    appendInt(out, ansNum[i]);
    out.push_back('/');
    appendInt(out, ansDen[i]);
    out.push_back('\n');
  }
  fwrite(out.data(), 1, out.size(), stdout);
  return 0;
}

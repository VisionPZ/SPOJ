#include <cstdio>
#include <vector>

class FastInput {
 public:
  bool nextInt(int& value) {
    char ch;
    if (!nextChar(ch)) return false;
    while (ch <= ' ') {
      if (!nextChar(ch)) return false;
    }
    int sign = 1;
    if (ch == '-') {
      sign = -1;
      if (!nextChar(ch)) return false;
    }
    int result = 0;
    while (ch >= '0' && ch <= '9') {
      result = result * 10 + (ch - '0');
      if (!nextChar(ch)) break;
    }
    value = sign * result;
    return true;
  }

  bool nextRow(char* out, int count) {
    int written = 0;
    while (written < count) {
      char ch;
      if (!nextChar(ch)) return false;
      if (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') continue;
      out[written++] = ch;
    }
    return true;
  }

 private:
  static const std::size_t kBufferSize = 1 << 16;

  bool nextChar(char& ch) {
    if (position == length && !refill()) return false;
    ch = buffer[position++];
    return true;
  }

  bool refill() {
    length = std::fread(buffer, 1, kBufferSize, stdin);
    position = 0;
    return length > 0;
  }

  char buffer[kBufferSize];
  std::size_t length = 0;
  std::size_t position = 0;
};

struct Segment {
  int a;
  int b;
  int c;
};

int main() {
  FastInput input;
  int testCount = 0;
  if (!input.nextInt(testCount)) return 0;
  for (int test = 0; test < testCount; ++test) {
    int n = 0;
    int m = 0;
    if (!input.nextInt(n) || !input.nextInt(m)) return 0;
    const int cellCount = n * m;
    std::vector<char> blocked(cellCount, 0);
    int start = -1;
    int finish = -1;
    bool hasBlock = false;
    char row[1005];
    for (int i = 0; i < n; ++i) {
      if (!input.nextRow(row, m)) return 0;
      for (int j = 0; j < m; ++j) {
        const int id = i * m + j;
        if (row[j] == 'X') {
          blocked[id] = 1;
          hasBlock = true;
        } else if (row[j] == 'S') {
          start = id;
        } else if (row[j] == 'F') {
          finish = id;
        }
      }
    }
    int answer = -1;
    if (start == finish) {
      answer = 0;
    } else {
      const int si = start / m;
      const int sj = start % m;
      const int fi = finish / m;
      const int fj = finish % m;
      const bool aligned = si == fi || sj == fj ||
                           si - fi == sj - fj || si - fi == fj - sj;
      bool clear = aligned;
      if (clear) {
        const int di = (fi > si) - (fi < si);
        const int dj = (fj > sj) - (fj < sj);
        int i = si + di;
        int j = sj + dj;
        while (i != fi || j != fj) {
          if (blocked[i * m + j]) {
            clear = false;
            break;
          }
          i += di;
          j += dj;
        }
      }
      if (clear) {
        answer = 1;
      } else if (!hasBlock) {
        answer = 2;
      }
    }
    if (answer < 0) {
      std::vector<int> segId[4];
      std::vector<Segment> segs[4];
      for (int family = 0; family < 4; ++family) segId[family].assign(cellCount, -1);
      for (int i = 0; i < n; ++i) {
        int j = 0;
        while (j < m) {
          const int base = i * m;
          if (blocked[base + j]) {
            ++j;
            continue;
          }
          const int left = j;
          while (j < m && !blocked[base + j]) ++j;
          const int right = j - 1;
          const int id = static_cast<int>(segs[0].size());
          segs[0].push_back({i, left, right});
          for (int k = left; k <= right; ++k) segId[0][base + k] = id;
        }
      }
      for (int j = 0; j < m; ++j) {
        int i = 0;
        while (i < n) {
          if (blocked[i * m + j]) {
            ++i;
            continue;
          }
          const int top = i;
          while (i < n && !blocked[i * m + j]) ++i;
          const int bottom = i - 1;
          const int id = static_cast<int>(segs[1].size());
          segs[1].push_back({j, top, bottom});
          for (int k = top; k <= bottom; ++k) segId[1][k * m + j] = id;
        }
      }
      auto walk = [&](int family, int i0, int j0, int di, int dj) {
        int i = i0;
        int j = j0;
        while (i >= 0 && i < n && j >= 0 && j < m) {
          if (blocked[i * m + j]) {
            i += di;
            j += dj;
            continue;
          }
          const int beginI = i;
          const int beginJ = j;
          while (i >= 0 && i < n && j >= 0 && j < m && !blocked[i * m + j]) {
            i += di;
            j += dj;
          }
          const int length = i - beginI;
          const int id = static_cast<int>(segs[family].size());
          segs[family].push_back({beginI, beginJ, length});
          for (int k = 0; k < length; ++k) {
            segId[family][(beginI + k * di) * m + beginJ + k * dj] = id;
          }
        }
      };
      for (int j = 0; j < m; ++j) walk(2, 0, j, 1, 1);
      for (int i = 1; i < n; ++i) walk(2, i, 0, 1, 1);
      for (int j = 0; j < m; ++j) walk(3, 0, j, 1, -1);
      for (int i = 1; i < n; ++i) walk(3, i, m - 1, 1, -1);
      std::vector<int> dist(cellCount, -1);
      std::vector<int> queue;
      queue.reserve(cellCount);
      std::vector<char> used[4];
      for (int family = 0; family < 4; ++family) {
        used[family].assign(segs[family].size(), 0);
      }
      dist[start] = 0;
      queue.push_back(start);
      std::size_t head = 0;
      while (head < queue.size()) {
        const int cell = queue[head++];
        const int nextDist = dist[cell] + 1;
        for (int family = 0; family < 4 && answer < 0; ++family) {
          const int id = segId[family][cell];
          if (used[family][id]) continue;
          used[family][id] = 1;
          const Segment& seg = segs[family][id];
          auto relax = [&](int u) {
            if (dist[u] < 0) {
              dist[u] = nextDist;
              if (u == finish) {
                answer = nextDist;
              } else {
                queue.push_back(u);
              }
            }
          };
          if (family == 0) {
            for (int k = seg.b; k <= seg.c && answer < 0; ++k) relax(seg.a * m + k);
          } else if (family == 1) {
            for (int k = seg.b; k <= seg.c && answer < 0; ++k) relax(k * m + seg.a);
          } else if (family == 2) {
            for (int k = 0; k < seg.c && answer < 0; ++k) {
              relax((seg.a + k) * m + seg.b + k);
            }
          } else {
            for (int k = 0; k < seg.c && answer < 0; ++k) {
              relax((seg.a + k) * m + seg.b - k);
            }
          }
        }
        if (answer >= 0) break;
      }
    }
    std::printf("%d\n", answer);
  }
  return 0;
}

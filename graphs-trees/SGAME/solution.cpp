#include <cstdio>

static char buffer[1 << 16];
static int length = 0;
static int offset = 0;

static int nextInt(bool &ok) {
  int sign = 1;
  int value = 0;
  char c;
  for (;;) {
    if (offset == length) {
      length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
      offset = 0;
      if (length <= 0) {
        ok = false;
        return 0;
      }
    }
    c = buffer[offset++];
    if (c == '-') {
      sign = -1;
    } else if (c >= '0' && c <= '9') {
      value = c - '0';
      break;
    }
  }
  for (;;) {
    if (offset == length) {
      length = static_cast<int>(std::fread(buffer, 1, sizeof(buffer), stdin));
      offset = 0;
      if (length <= 0) break;
    }
    c = buffer[offset];
    if (c < '0' || c > '9') break;
    value = value * 10 + (c - '0');
    offset++;
  }
  ok = true;
  return sign * value;
}

static int parent[305];

static int find(int x) {
  while (parent[x] != x) {
    parent[x] = parent[parent[x]];
    x = parent[x];
  }
  return x;
}

int main() {
  bool ok = true;
  int testCount = nextInt(ok);
  if (!ok) return 0;
  int degree[305];
  bool present[305];
  for (int test = 0; test < testCount; test++) {
    int start = nextInt(ok);
    for (int vertex = 1; vertex <= 300; vertex++) {
      parent[vertex] = vertex;
      degree[vertex] = 0;
      present[vertex] = false;
    }
    int edgeCount = 0;
    for (;;) {
      int first = nextInt(ok);
      int second = nextInt(ok);
      if (!ok) return 0;
      if (first == -1 && second == -1) break;
      edgeCount++;
      present[first] = true;
      present[second] = true;
      degree[first]++;
      degree[second]++;
      int rootFirst = find(first);
      int rootSecond = find(second);
      if (rootFirst != rootSecond) parent[rootFirst] = rootSecond;
    }
    bool possible = true;
    for (int vertex = 1; vertex <= 300; vertex++) {
      if (degree[vertex] % 2 != 0) possible = false;
    }
    if (edgeCount > 0) {
      int component = -1;
      for (int vertex = 1; vertex <= 300; vertex++) {
        if (present[vertex]) {
          component = find(vertex);
          break;
        }
      }
      if (!present[start] || find(start) != component) possible = false;
      for (int vertex = 1; vertex <= 300; vertex++) {
        if (present[vertex] && find(vertex) != component) possible = false;
      }
    }
    std::puts(possible ? "YES" : "NO");
  }
  return 0;
}

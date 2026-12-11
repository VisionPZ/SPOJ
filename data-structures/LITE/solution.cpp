#include <cstdio>
#include <vector>

static std::vector<int> tree;
static std::vector<char> lazy;

static void apply(int node, int left, int right) {
  tree[node] = (right - left + 1) - tree[node];
  lazy[node] ^= 1;
}

static void push(int node, int left, int right) {
  if (!lazy[node] || left == right) return;
  const int middle = (left + right) / 2;
  apply(node * 2, left, middle);
  apply(node * 2 + 1, middle + 1, right);
  lazy[node] = 0;
}

static void update(int node, int left, int right, int from, int to) {
  if (to < left || right < from) return;
  if (from <= left && right <= to) {
    apply(node, left, right);
    return;
  }
  push(node, left, right);
  const int middle = (left + right) / 2;
  update(node * 2, left, middle, from, to);
  update(node * 2 + 1, middle + 1, right, from, to);
  tree[node] = tree[node * 2] + tree[node * 2 + 1];
}

static int query(int node, int left, int right, int from, int to) {
  if (to < left || right < from) return 0;
  if (from <= left && right <= to) return tree[node];
  push(node, left, right);
  const int middle = (left + right) / 2;
  return query(node * 2, left, middle, from, to) +
         query(node * 2 + 1, middle + 1, right, from, to);
}

int main() {
  int lightCount, operationCount;
  if (std::scanf("%d %d", &lightCount, &operationCount) != 2) return 0;
  tree.assign(4 * lightCount + 4, 0);
  lazy.assign(4 * lightCount + 4, 0);
  for (int index = 0; index < operationCount; index++) {
    int operation, from, to;
    if (std::scanf("%d %d %d", &operation, &from, &to) != 3) return 0;
    if (operation == 0) {
      update(1, 1, lightCount, from, to);
    } else {
      std::printf("%d\n", query(1, 1, lightCount, from, to));
    }
  }
  return 0;
}

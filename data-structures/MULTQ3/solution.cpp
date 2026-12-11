#include <cstdio>
#include <vector>

static std::vector<int> remainder0;
static std::vector<int> remainder1;
static std::vector<int> remainder2;
static std::vector<int> lazy;

static void build(int node, int left, int right) {
  remainder0[node] = right - left + 1;
  if (left == right) return;
  const int middle = (left + right) / 2;
  build(node * 2, left, middle);
  build(node * 2 + 1, middle + 1, right);
}

static void apply(int node) {
  const int saved = remainder2[node];
  remainder2[node] = remainder1[node];
  remainder1[node] = remainder0[node];
  remainder0[node] = saved;
  lazy[node] = (lazy[node] + 1) % 3;
}

static void push(int node) {
  if (lazy[node] == 0) return;
  for (int step = 0; step < lazy[node]; step++) {
    apply(node * 2);
    apply(node * 2 + 1);
  }
  lazy[node] = 0;
}

static void update(int node, int left, int right, int from, int to) {
  if (to < left || right < from) return;
  if (from <= left && right <= to) {
    apply(node);
    return;
  }
  push(node);
  const int middle = (left + right) / 2;
  update(node * 2, left, middle, from, to);
  update(node * 2 + 1, middle + 1, right, from, to);
  remainder0[node] = remainder0[node * 2] + remainder0[node * 2 + 1];
  remainder1[node] = remainder1[node * 2] + remainder1[node * 2 + 1];
  remainder2[node] = remainder2[node * 2] + remainder2[node * 2 + 1];
}

static int query(int node, int left, int right, int from, int to) {
  if (to < left || right < from) return 0;
  if (from <= left && right <= to) return remainder0[node];
  push(node);
  const int middle = (left + right) / 2;
  return query(node * 2, left, middle, from, to) +
         query(node * 2 + 1, middle + 1, right, from, to);
}

int main() {
  int elementCount, operationCount;
  if (std::scanf("%d %d", &elementCount, &operationCount) != 2) return 0;
  remainder0.assign(4 * elementCount + 4, 0);
  remainder1.assign(4 * elementCount + 4, 0);
  remainder2.assign(4 * elementCount + 4, 0);
  lazy.assign(4 * elementCount + 4, 0);
  build(1, 0, elementCount - 1);
  for (int index = 0; index < operationCount; index++) {
    int operation, from, to;
    if (std::scanf("%d %d %d", &operation, &from, &to) != 3) return 0;
    if (operation == 0) {
      update(1, 0, elementCount - 1, from, to);
    } else {
      std::printf("%d\n", query(1, 0, elementCount - 1, from, to));
    }
  }
  return 0;
}

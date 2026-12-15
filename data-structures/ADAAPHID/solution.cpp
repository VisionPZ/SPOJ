#include <cstdio>

struct Node {
  long long key;
  int value;
  int sum;
  unsigned priority;
  int left;
  int right;
};

static Node nodes[300005];
static int poolSize = 0;
static unsigned randomState = 2463534242u;

static unsigned nextPriority() {
  randomState ^= randomState << 13;
  randomState ^= randomState >> 17;
  randomState ^= randomState << 5;
  return randomState;
}

static int subtreeSum(int index) {
  return index < 0 ? 0 : nodes[index].sum;
}

static void pull(int index) {
  nodes[index].sum = nodes[index].value + subtreeSum(nodes[index].left) +
                     subtreeSum(nodes[index].right);
}

static int rotateRight(int root) {
  int child = nodes[root].left;
  nodes[root].left = nodes[child].right;
  nodes[child].right = root;
  pull(root);
  pull(child);
  return child;
}

static int rotateLeft(int root) {
  int child = nodes[root].right;
  nodes[root].right = nodes[child].left;
  nodes[child].left = root;
  pull(root);
  pull(child);
  return child;
}

static int insert(int root, int node) {
  if (root < 0) {
    return node;
  }
  if (nodes[node].key == nodes[root].key) {
    nodes[root].value += nodes[node].value;
    pull(root);
    return root;
  }
  if (nodes[node].key < nodes[root].key) {
    nodes[root].left = insert(nodes[root].left, node);
    if (nodes[nodes[root].left].priority > nodes[root].priority) {
      root = rotateRight(root);
    }
  } else {
    nodes[root].right = insert(nodes[root].right, node);
    if (nodes[nodes[root].right].priority > nodes[root].priority) {
      root = rotateLeft(root);
    }
  }
  pull(root);
  return root;
}

static int prefixSum(int root, long long key) {
  int total = 0;
  while (root >= 0) {
    if (nodes[root].key <= key) {
      total += subtreeSum(nodes[root].left) + nodes[root].value;
      root = nodes[root].right;
    } else {
      root = nodes[root].left;
    }
  }
  return total;
}

int main() {
  std::setvbuf(stdin, nullptr, _IOFBF, 1 << 20);
  std::setvbuf(stdout, nullptr, _IOFBF, 1 << 20);
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) {
    return 0;
  }
  int root = -1;
  long long last = 0;
  for (int query = 0; query < queryCount; query++) {
    long long encodedId;
    long long encodedValue;
    if (std::scanf("%lld %lld", &encodedId, &encodedValue) != 2) {
      return 0;
    }
    long long aphidId = encodedId ^ last;
    int value = static_cast<int>(encodedValue ^ last);
    nodes[poolSize] = {aphidId, value, value, nextPriority(), -1, -1};
    root = insert(root, poolSize);
    poolSize++;
    last = prefixSum(root, aphidId);
    std::printf("%lld %lld\n", aphidId, last);
  }
  return 0;
}

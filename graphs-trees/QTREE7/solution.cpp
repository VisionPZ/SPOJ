#include <cstdio>
#include <vector>
#include <queue>
#include <algorithm>

namespace {

const int MAX_NODES = 100005;
const long long NEGATIVE_INFINITY = -(1LL << 60);

class FastInput {
 public:
  FastInput() : position(0), length(0) {}

  int nextInt() {
    int value = 0;
    int sign = 1;
    char symbol = read();
    while (symbol != 0 && symbol != '-' && (symbol < '0' || symbol > '9')) symbol = read();
    if (symbol == 0) return 0;
    if (symbol == '-') {
      sign = -1;
      symbol = read();
    }
    while (symbol >= '0' && symbol <= '9') {
      value = value * 10 + (symbol - '0');
      symbol = read();
    }
    return value * sign;
  }

 private:
  char read() {
    if (position == length) {
      length = static_cast<int>(std::fread(buffer, 1, BUFFER_SIZE, stdin));
      position = 0;
      if (length == 0) return 0;
    }
    return buffer[position++];
  }

  static const int BUFFER_SIZE = 1 << 20;
  char buffer[BUFFER_SIZE];
  int position;
  int length;
};

class FastOutput {
 public:
  FastOutput() : used(0) {}

  void writeLongLong(long long value) {
    char digits[24];
    int count = 0;
    if (value == 0) {
      digits[count++] = '0';
    }
    bool negative = value < 0;
    unsigned long long magnitude = negative
        ? static_cast<unsigned long long>(-(value + 1)) + 1
        : static_cast<unsigned long long>(value);
    while (magnitude > 0) {
      digits[count++] = static_cast<char>('0' + magnitude % 10);
      magnitude /= 10;
    }
    if (negative) {
      if (used == CAPACITY) flush();
      buffer[used++] = '-';
    }
    while (count > 0) {
      if (used == CAPACITY) flush();
      buffer[used++] = digits[--count];
    }
    if (used == CAPACITY) flush();
    buffer[used++] = '\n';
  }

  void flush() {
    if (used > 0) {
      std::fwrite(buffer, 1, used, stdout);
      used = 0;
    }
  }

 private:
  static const int CAPACITY = 1 << 20;
  char buffer[CAPACITY];
  int used;
};

int childNode[MAX_NODES][2];
int parentNode[MAX_NODES];
int nodeColor[MAX_NODES];
long long nodeWeight[MAX_NODES];
bool uniformColor[MAX_NODES][2];
long long prefixMax[MAX_NODES][2];
long long suffixMax[MAX_NODES][2];
long long virtualMax[MAX_NODES][2];
std::priority_queue<int> virtualHeap[MAX_NODES][2];
std::priority_queue<int> removedHeap[MAX_NODES][2];

long long heapTop(int node, int color) {
  std::priority_queue<int>& mainHeap = virtualHeap[node][color];
  std::priority_queue<int>& removed = removedHeap[node][color];
  while (!removed.empty() && !mainHeap.empty() && mainHeap.top() == removed.top()) {
    mainHeap.pop();
    removed.pop();
  }
  return mainHeap.empty() ? NEGATIVE_INFINITY : mainHeap.top();
}

void heapPush(int node, int color, int value) {
  virtualHeap[node][color].push(value);
  virtualMax[node][color] = heapTop(node, color);
}

void heapErase(int node, int color, int value) {
  removedHeap[node][color].push(value);
  virtualMax[node][color] = heapTop(node, color);
}

void pushUp(int node) {
  int left = childNode[node][0];
  int right = childNode[node][1];
  int color = nodeColor[node];
  for (int side = 0; side < 2; side++) {
    bool same = (color == side);
    bool leftUniform = uniformColor[left][side];
    bool rightUniform = uniformColor[right][side];
    uniformColor[node][side] = same && leftUniform && rightUniform;
    long long own = same ? std::max(nodeWeight[node], virtualMax[node][side])
                         : NEGATIVE_INFINITY;
    long long leftPrefix = prefixMax[left][side];
    long long rightPrefix = prefixMax[right][side];
    long long leftSuffix = suffixMax[left][side];
    long long rightSuffix = suffixMax[right][side];
    if (left != 0 && !leftUniform) {
      prefixMax[node][side] = leftPrefix;
    } else if (same) {
      prefixMax[node][side] = std::max(std::max(leftPrefix, own), rightPrefix);
    } else {
      prefixMax[node][side] = leftPrefix;
    }
    if (right != 0 && !rightUniform) {
      suffixMax[node][side] = rightSuffix;
    } else if (same) {
      suffixMax[node][side] = std::max(std::max(rightSuffix, own), leftSuffix);
    } else {
      suffixMax[node][side] = rightSuffix;
    }
  }
}

bool isAuxRoot(int node) {
  int parent = parentNode[node];
  return parent == 0 || (childNode[parent][0] != node && childNode[parent][1] != node);
}

void rotateUp(int node) {
  int parent = parentNode[node];
  int grand = parentNode[parent];
  int side = childNode[parent][1] == node ? 1 : 0;
  int middle = childNode[node][side ^ 1];
  if (!isAuxRoot(parent)) {
    childNode[grand][childNode[grand][1] == parent ? 1 : 0] = node;
  }
  parentNode[node] = grand;
  childNode[node][side ^ 1] = parent;
  parentNode[parent] = node;
  childNode[parent][side] = middle;
  if (middle != 0) parentNode[middle] = parent;
  pushUp(parent);
  pushUp(node);
}

void splayNode(int node) {
  while (!isAuxRoot(node)) {
    int parent = parentNode[node];
    int grand = parentNode[parent];
    if (!isAuxRoot(parent)) {
      bool sameSide = (childNode[parent][0] == node) == (childNode[grand][0] == parent);
      rotateUp(sameSide ? parent : node);
    }
    rotateUp(node);
  }
}

void accessNode(int node) {
  int last = 0;
  int current = node;
  while (current != 0) {
    splayNode(current);
    int right = childNode[current][1];
    for (int side = 0; side < 2; side++) {
      if (right != 0 && prefixMax[right][side] > NEGATIVE_INFINITY) {
        heapPush(current, side, static_cast<int>(prefixMax[right][side]));
      }
      if (last != 0 && prefixMax[last][side] > NEGATIVE_INFINITY) {
        heapErase(current, side, static_cast<int>(prefixMax[last][side]));
      }
    }
    childNode[current][1] = last;
    if (last != 0) parentNode[last] = current;
    pushUp(current);
    last = current;
    current = parentNode[current];
  }
  splayNode(node);
}

long long queryComponent(int node) {
  accessNode(node);
  return suffixMax[node][nodeColor[node]];
}

void toggleColor(int node) {
  accessNode(node);
  nodeColor[node] ^= 1;
  pushUp(node);
}

void setWeight(int node, long long value) {
  accessNode(node);
  nodeWeight[node] = value;
  pushUp(node);
}

}

int main() {
  uniformColor[0][0] = true;
  uniformColor[0][1] = true;
  prefixMax[0][0] = NEGATIVE_INFINITY;
  prefixMax[0][1] = NEGATIVE_INFINITY;
  suffixMax[0][0] = NEGATIVE_INFINITY;
  suffixMax[0][1] = NEGATIVE_INFINITY;
  virtualMax[0][0] = NEGATIVE_INFINITY;
  virtualMax[0][1] = NEGATIVE_INFINITY;
  FastInput input;
  int nodeCount = input.nextInt();
  if (nodeCount <= 0) return 0;
  std::vector<std::vector<int>> adjacency(nodeCount + 1);
  for (int edge = 0; edge < nodeCount - 1; edge++) {
    int first = input.nextInt();
    int second = input.nextInt();
    adjacency[first].push_back(second);
    adjacency[second].push_back(first);
  }
  for (int node = 1; node <= nodeCount; node++) {
    nodeColor[node] = input.nextInt();
    virtualMax[node][0] = NEGATIVE_INFINITY;
    virtualMax[node][1] = NEGATIVE_INFINITY;
  }
  for (int node = 1; node <= nodeCount; node++) nodeWeight[node] = input.nextInt();
  std::vector<int> order;
  order.reserve(nodeCount);
  std::vector<int> treeParent(nodeCount + 1, 0);
  order.push_back(1);
  for (std::size_t index = 0; index < order.size(); index++) {
    int node = order[index];
    for (int neighbor : adjacency[node]) {
      if (neighbor == treeParent[node]) continue;
      treeParent[neighbor] = node;
      order.push_back(neighbor);
    }
  }
  for (int index = nodeCount - 1; index >= 0; index--) {
    int node = order[index];
    int color = nodeColor[node];
    for (int side = 0; side < 2; side++) {
      bool same = (color == side);
      uniformColor[node][side] = same;
      long long own = same ? std::max(nodeWeight[node], virtualMax[node][side])
                           : NEGATIVE_INFINITY;
      prefixMax[node][side] = own;
      suffixMax[node][side] = own;
    }
    int parent = treeParent[node];
    if (parent != 0) {
      parentNode[node] = parent;
      for (int side = 0; side < 2; side++) {
        if (prefixMax[node][side] > NEGATIVE_INFINITY) {
          heapPush(parent, side, static_cast<int>(prefixMax[node][side]));
        }
      }
    }
  }
  int operationCount = input.nextInt();
  FastOutput output;
  for (int operation = 0; operation < operationCount; operation++) {
    int kind = input.nextInt();
    int node = input.nextInt();
    if (kind == 0) {
      output.writeLongLong(queryComponent(node));
    } else if (kind == 1) {
      toggleColor(node);
    } else {
      long long value = input.nextInt();
      setWeight(node, value);
    }
  }
  output.flush();
  return 0;
}

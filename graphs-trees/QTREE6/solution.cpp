#include <cstdio>
#include <vector>

namespace {

const int MAX_NODES = 100005;

class FastInput {
 public:
  FastInput() : position(0), length(0) {}

  int nextInt() {
    int value = 0;
    int sign = 1;
    char symbol = read();
    while (symbol != 0 && symbol != '-' && (symbol < '0' || symbol > '9')) symbol = read();
    if (symbol == 0) return -1;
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
  void writeLongLong(long long value) {
    char digits[24];
    int count = 0;
    if (value == 0) {
      digits[count++] = '0';
    }
    while (value > 0) {
      digits[count++] = static_cast<char>('0' + value % 10);
      value /= 10;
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
  int used = 0;
};

int childNode[MAX_NODES][2];
int parentNode[MAX_NODES];
bool nodeColor[MAX_NODES];
long long virtualSum[MAX_NODES][2];
int aggregateSlope[MAX_NODES][2];
long long aggregateOffset[MAX_NODES][2];
int sizeCount[MAX_NODES];
int onesCount[MAX_NODES];

bool isAuxRoot(int node) {
  int parent = parentNode[node];
  return parent == 0 || (childNode[parent][0] != node && childNode[parent][1] != node);
}

void pushUp(int node) {
  int left = childNode[node][0];
  int right = childNode[node][1];
  sizeCount[node] = sizeCount[left] + sizeCount[right] + 1;
  onesCount[node] = onesCount[left] + onesCount[right] + (nodeColor[node] ? 1 : 0);
  for (int color = 0; color < 2; color++) {
    int slopeNode = (nodeColor[node] ? 1 : 0) == color ? 1 : 0;
    int slopeLeft = aggregateSlope[left][color];
    int slopeRight = aggregateSlope[right][color];
    long long offsetLeft = aggregateOffset[left][color];
    long long offsetRight = aggregateOffset[right][color];
    long long offsetNode = slopeNode != 0 ? 1 + virtualSum[node][color] : 0;
    int slopeTail = slopeNode & slopeRight;
    long long offsetTail = (slopeNode != 0 ? offsetRight : 0) + offsetNode;
    aggregateSlope[node][color] = slopeLeft & slopeTail;
    aggregateOffset[node][color] = (slopeLeft != 0 ? offsetTail : 0) + offsetLeft;
  }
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
    for (int color = 0; color < 2; color++) {
      virtualSum[current][color] += aggregateOffset[right][color];
      virtualSum[current][color] -= aggregateOffset[last][color];
    }
    childNode[current][1] = last;
    pushUp(current);
    last = current;
    current = parentNode[current];
  }
  splayNode(node);
}

bool isColor(int node, int color) {
  return (nodeColor[node] ? 1 : 0) == color;
}

bool hasOtherColor(int node, int color) {
  return color == 0 ? onesCount[node] > 0 : sizeCount[node] - onesCount[node] > 0;
}

int findRunTop(int root, int color) {
  int node = root;
  int boundary = 0;
  while (node != 0) {
    int right = childNode[node][1];
    if (right != 0 && hasOtherColor(right, color)) {
      node = right;
      continue;
    }
    if (!isColor(node, color)) {
      boundary = node;
      break;
    }
    node = childNode[node][0];
  }
  if (boundary == 0) {
    int first = root;
    while (childNode[first][0] != 0) first = childNode[first][0];
    return first;
  }
  splayNode(boundary);
  int top = childNode[boundary][1];
  while (childNode[top][0] != 0) top = childNode[top][0];
  return top;
}

long long queryComponent(int node) {
  accessNode(node);
  int color = nodeColor[node] ? 1 : 0;
  int top = findRunTop(node, color);
  splayNode(top);
  return 1 + virtualSum[top][color] + aggregateOffset[childNode[top][1]][color];
}

void toggleColor(int node) {
  accessNode(node);
  nodeColor[node] = !nodeColor[node];
  pushUp(node);
}

}

int main() {
  aggregateSlope[0][0] = 1;
  aggregateSlope[0][1] = 1;
  FastInput input;
  FastOutput output;
  int nodeCount = input.nextInt();
  if (nodeCount < 0) return 0;
  std::vector<std::vector<int>> adjacency(nodeCount + 1);
  for (int edge = 0; edge < nodeCount - 1; edge++) {
    int first = input.nextInt();
    int second = input.nextInt();
    if (first < 0 || second < 0) return 0;
    adjacency[first].push_back(second);
    adjacency[second].push_back(first);
  }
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
  std::vector<int> subtreeSize(nodeCount + 1, 1);
  for (int index = nodeCount - 1; index > 0; index--) {
    int node = order[index];
    subtreeSize[treeParent[node]] += subtreeSize[node];
  }
  for (int node = 1; node <= nodeCount; node++) {
    nodeColor[node] = true;
    sizeCount[node] = 1;
    onesCount[node] = 1;
    virtualSum[node][1] = subtreeSize[node] - 1;
    pushUp(node);
  }
  for (int node = 2; node <= nodeCount; node++) {
    parentNode[node] = treeParent[node];
  }
  int operationCount = input.nextInt();
  if (operationCount < 0) return 0;
  for (int operation = 0; operation < operationCount; operation++) {
    int kind = input.nextInt();
    int node = input.nextInt();
    if (kind < 0 || node < 0) return 0;
    if (kind == 0) {
      output.writeLongLong(queryComponent(node));
    } else {
      toggleColor(node);
    }
  }
  output.flush();
  return 0;
}

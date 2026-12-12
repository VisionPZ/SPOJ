#include <algorithm>
#include <cstdint>
#include <cstdio>

namespace {

const int MAX_NODES = 200005;
const long long NEG_INF = -(1LL << 60);

int leftChild[MAX_NODES];
int rightChild[MAX_NODES];
int subtreeSize[MAX_NODES];
int value[MAX_NODES];
std::uint32_t priority[MAX_NODES];
long long totalSum[MAX_NODES];
long long bestPrefix[MAX_NODES];
long long bestSuffix[MAX_NODES];
long long bestSubarray[MAX_NODES];
int nodeCount = 0;
std::uint32_t randomState = 2463534242u;

std::uint32_t nextRandom() {
  randomState ^= randomState << 13;
  randomState ^= randomState >> 17;
  randomState ^= randomState << 5;
  return randomState;
}

int makeNode(int number) {
  ++nodeCount;
  leftChild[nodeCount] = 0;
  rightChild[nodeCount] = 0;
  subtreeSize[nodeCount] = 1;
  value[nodeCount] = number;
  priority[nodeCount] = nextRandom();
  totalSum[nodeCount] = number;
  bestPrefix[nodeCount] = number;
  bestSuffix[nodeCount] = number;
  bestSubarray[nodeCount] = number;
  return nodeCount;
}

void pull(int node) {
  int left = leftChild[node];
  int right = rightChild[node];
  subtreeSize[node] = subtreeSize[left] + subtreeSize[right] + 1;
  totalSum[node] = totalSum[left] + totalSum[right] + value[node];
  long long throughNode = totalSum[left] + value[node];
  bestPrefix[node] = std::max(std::max(bestPrefix[left], throughNode),
                             throughNode + bestPrefix[right]);
  long long fromRight = totalSum[right] + value[node];
  bestSuffix[node] = std::max(std::max(bestSuffix[right], fromRight),
                             fromRight + bestSuffix[left]);
  long long crossing = std::max(0LL, bestSuffix[left]) + value[node] +
                       std::max(0LL, bestPrefix[right]);
  bestSubarray[node] =
      std::max(std::max(bestSubarray[left], bestSubarray[right]), crossing);
}

int mergeTrees(int first, int second) {
  if (first == 0) return second;
  if (second == 0) return first;
  if (priority[first] > priority[second]) {
    rightChild[first] = mergeTrees(rightChild[first], second);
    pull(first);
    return first;
  }
  leftChild[second] = mergeTrees(first, leftChild[second]);
  pull(second);
  return second;
}

void splitTree(int node, int prefixLength, int& first, int& second) {
  if (node == 0) {
    first = 0;
    second = 0;
    return;
  }
  if (subtreeSize[leftChild[node]] < prefixLength) {
    first = node;
    splitTree(rightChild[node], prefixLength - subtreeSize[leftChild[node]] - 1,
              rightChild[node], second);
    pull(first);
  } else {
    second = node;
    splitTree(leftChild[node], prefixLength, first, leftChild[node]);
    pull(second);
  }
}

}

int main() {
  bestPrefix[0] = NEG_INF;
  bestSuffix[0] = NEG_INF;
  bestSubarray[0] = NEG_INF;
  int count = 0;
  if (std::scanf("%d", &count) != 1) return 0;
  int root = 0;
  for (int index = 0; index < count; ++index) {
    int number = 0;
    if (std::scanf("%d", &number) != 1) return 0;
    root = mergeTrees(root, makeNode(number));
  }
  int operationCount = 0;
  if (std::scanf("%d", &operationCount) != 1) return 0;
  for (int index = 0; index < operationCount; ++index) {
    char operation = 0;
    if (std::scanf(" %c", &operation) != 1) return 0;
    if (operation == 'I') {
      int position = 0;
      int number = 0;
      if (std::scanf("%d %d", &position, &number) != 2) return 0;
      int first = 0;
      int second = 0;
      splitTree(root, position - 1, first, second);
      root = mergeTrees(mergeTrees(first, makeNode(number)), second);
    } else if (operation == 'D') {
      int position = 0;
      if (std::scanf("%d", &position) != 1) return 0;
      int first = 0;
      int rest = 0;
      splitTree(root, position, first, rest);
      int kept = 0;
      int removed = 0;
      splitTree(first, position - 1, kept, removed);
      root = mergeTrees(kept, rest);
    } else if (operation == 'R') {
      int position = 0;
      int number = 0;
      if (std::scanf("%d %d", &position, &number) != 2) return 0;
      int first = 0;
      int rest = 0;
      splitTree(root, position, first, rest);
      int kept = 0;
      int replaced = 0;
      splitTree(first, position - 1, kept, replaced);
      value[replaced] = number;
      pull(replaced);
      root = mergeTrees(mergeTrees(kept, replaced), rest);
    } else {
      int firstPosition = 0;
      int secondPosition = 0;
      if (std::scanf("%d %d", &firstPosition, &secondPosition) != 2) return 0;
      int first = 0;
      int rest = 0;
      splitTree(root, secondPosition, first, rest);
      int before = 0;
      int middle = 0;
      splitTree(first, firstPosition - 1, before, middle);
      std::printf("%lld\n", bestSubarray[middle]);
      root = mergeTrees(mergeTrees(before, middle), rest);
    }
  }
  return 0;
}

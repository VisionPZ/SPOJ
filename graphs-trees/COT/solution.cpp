#include <algorithm>
#include <cstdio>
#include <vector>

static std::vector<int> leftChild;
static std::vector<int> rightChild;
static std::vector<int> nodeCount;

static int createNode(int previous) {
  leftChild.push_back(leftChild[previous]);
  rightChild.push_back(rightChild[previous]);
  nodeCount.push_back(nodeCount[previous]);
  return static_cast<int>(leftChild.size()) - 1;
}

static int insertVersion(int previous, int leftBound, int rightBound, int position) {
  const int node = createNode(previous);
  nodeCount[node]++;
  if (leftBound == rightBound) return node;
  const int middle = (leftBound + rightBound) / 2;
  if (position <= middle) {
    leftChild[node] = insertVersion(leftChild[previous], leftBound, middle, position);
  } else {
    rightChild[node] = insertVersion(rightChild[previous], middle + 1, rightBound, position);
  }
  return node;
}

static int kthSmallest(int first, int second, int common, int above, int leftBound,
                       int rightBound, int rank) {
  if (leftBound == rightBound) return leftBound;
  const int middle = (leftBound + rightBound) / 2;
  const int leftCount = nodeCount[leftChild[first]] + nodeCount[leftChild[second]]
      - nodeCount[leftChild[common]] - nodeCount[leftChild[above]];
  if (rank <= leftCount) {
    return kthSmallest(leftChild[first], leftChild[second], leftChild[common],
                       leftChild[above], leftBound, middle, rank);
  }
  return kthSmallest(rightChild[first], rightChild[second], rightChild[common],
                     rightChild[above], middle + 1, rightBound, rank - leftCount);
}

static std::vector<int> depth;
static std::vector<std::vector<int>> up;

static int lowestCommonAncestor(int first, int second) {
  if (depth[first] < depth[second]) std::swap(first, second);
  int difference = depth[first] - depth[second];
  for (int level = 0; difference; level++, difference >>= 1) {
    if (difference & 1) first = up[level][first];
  }
  if (first == second) return first;
  for (int level = static_cast<int>(up.size()) - 1; level >= 0; level--) {
    if (up[level][first] != up[level][second]) {
      first = up[level][first];
      second = up[level][second];
    }
  }
  return up[0][first];
}

int main() {
  int treeNodes, queryCount;
  if (std::scanf("%d %d", &treeNodes, &queryCount) != 2) return 0;
  std::vector<int> weight(treeNodes + 1);
  std::vector<int> compressed;
  for (int node = 1; node <= treeNodes; node++) {
    if (std::scanf("%d", &weight[node]) != 1) return 0;
    compressed.push_back(weight[node]);
  }
  std::sort(compressed.begin(), compressed.end());
  compressed.erase(std::unique(compressed.begin(), compressed.end()), compressed.end());
  for (int node = 1; node <= treeNodes; node++) {
    weight[node] = static_cast<int>(
        std::lower_bound(compressed.begin(), compressed.end(), weight[node]) - compressed.begin()) + 1;
  }
  std::vector<std::vector<int>> adjacency(treeNodes + 1);
  for (int index = 0; index < treeNodes - 1; index++) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    adjacency[first].push_back(second);
    adjacency[second].push_back(first);
  }
  std::vector<int> parent(treeNodes + 1, 0);
  depth.assign(treeNodes + 1, 0);
  std::vector<int> order;
  order.reserve(treeNodes);
  std::vector<int> stack = {1};
  parent[1] = 0;
  depth[1] = 0;
  std::vector<char> visited(treeNodes + 1, 0);
  visited[1] = 1;
  while (!stack.empty()) {
    const int node = stack.back();
    stack.pop_back();
    order.push_back(node);
    for (const int next : adjacency[node]) {
      if (visited[next]) continue;
      visited[next] = 1;
      parent[next] = node;
      depth[next] = depth[node] + 1;
      stack.push_back(next);
    }
  }
  int levels = 1;
  while ((1 << levels) <= treeNodes) levels++;
  up.assign(levels, std::vector<int>(treeNodes + 1, 0));
  for (int node = 1; node <= treeNodes; node++) up[0][node] = parent[node];
  for (int level = 1; level < levels; level++) {
    for (int node = 1; node <= treeNodes; node++) {
      up[level][node] = up[level - 1][up[level - 1][node]];
    }
  }
  leftChild.assign(1, 0);
  rightChild.assign(1, 0);
  nodeCount.assign(1, 0);
  std::vector<int> root(treeNodes + 1, 0);
  const int valueRange = static_cast<int>(compressed.size());
  for (const int node : order) {
    root[node] = insertVersion(root[parent[node]], 1, valueRange, weight[node]);
  }
  for (int index = 0; index < queryCount; index++) {
    int first, second, rank;
    if (std::scanf("%d %d %d", &first, &second, &rank) != 3) return 0;
    const int common = lowestCommonAncestor(first, second);
    const int position = kthSmallest(root[first], root[second], root[common],
                                    root[parent[common]], 1, valueRange, rank);
    std::printf("%d\n", compressed[position - 1]);
  }
  return 0;
}

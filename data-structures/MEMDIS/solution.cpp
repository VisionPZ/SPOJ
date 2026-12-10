#include <algorithm>
#include <climits>
#include <cstdio>
#include <functional>
#include <queue>
#include <tuple>
#include <vector>

struct Program {
  int apply;
  int cells;
  int run;
};

static const int maxNodes = 60005;
static int leftNode[maxNodes], rightNode[maxNodes], priorityNode[maxNodes];
static int startKey[maxNodes], blockLength[maxNodes], subtreeMax[maxNodes];
static int nodeCount, root;
static unsigned int randomState = 2463534242u;

static int nextRandom() {
  randomState ^= randomState << 13;
  randomState ^= randomState >> 17;
  randomState ^= randomState << 5;
  return static_cast<int>(randomState);
}

static void updateNode(int node) {
  subtreeMax[node] = std::max(blockLength[node],
      std::max(leftNode[node] ? subtreeMax[leftNode[node]] : 0,
               rightNode[node] ? subtreeMax[rightNode[node]] : 0));
}

static int createNode(int start, int length) {
  const int node = ++nodeCount;
  leftNode[node] = 0;
  rightNode[node] = 0;
  startKey[node] = start;
  blockLength[node] = length;
  subtreeMax[node] = length;
  priorityNode[node] = nextRandom();
  return node;
}

static void split(int node, int key, int &first, int &second) {
  if (!node) {
    first = 0;
    second = 0;
    return;
  }
  if (startKey[node] < key) {
    first = node;
    split(rightNode[node], key, rightNode[node], second);
  } else {
    second = node;
    split(leftNode[node], key, first, leftNode[node]);
  }
  updateNode(node);
}

static int mergeTrees(int first, int second) {
  if (!first || !second) return first ? first : second;
  if (priorityNode[first] > priorityNode[second]) {
    rightNode[first] = mergeTrees(rightNode[first], second);
    updateNode(first);
    return first;
  }
  leftNode[second] = mergeTrees(first, leftNode[second]);
  updateNode(second);
  return second;
}

static void insertBlock(int start, int length) {
  int first, second;
  split(root, start, first, second);
  root = mergeTrees(mergeTrees(first, createNode(start, length)), second);
}

static void eraseBlock(int start) {
  int first, second, middle;
  split(root, start, first, second);
  split(second, start + 1, middle, second);
  root = mergeTrees(first, second);
}

static int leftmostFitting(int node, int cells) {
  if (!node || subtreeMax[node] < cells) return 0;
  if (leftNode[node] && subtreeMax[leftNode[node]] >= cells) {
    return leftmostFitting(leftNode[node], cells);
  }
  if (blockLength[node] >= cells) return node;
  return leftmostFitting(rightNode[node], cells);
}

static int floorBlock(int node, int key, int candidate) {
  if (!node) return candidate;
  if (startKey[node] < key) return floorBlock(rightNode[node], key, node);
  return floorBlock(leftNode[node], key, candidate);
}

static int ceilBlock(int node, int key, int candidate) {
  if (!node) return candidate;
  if (startKey[node] > key) return ceilBlock(leftNode[node], key, node);
  return ceilBlock(rightNode[node], key, candidate);
}

static bool allocateCells(int cells, int &address) {
  const int node = leftmostFitting(root, cells);
  if (!node) return false;
  address = startKey[node];
  const int length = blockLength[node];
  eraseBlock(address);
  if (length > cells) insertBlock(address + cells, length - cells);
  return true;
}

static void releaseBlock(int address, int cells) {
  const int before = floorBlock(root, address, 0);
  const int after = ceilBlock(root, address, 0);
  if (before && startKey[before] + blockLength[before] == address) {
    address = startKey[before];
    cells += blockLength[before];
    eraseBlock(startKey[before]);
  }
  if (after && address + cells == startKey[after]) {
    cells += blockLength[after];
    eraseBlock(startKey[after]);
  }
  insertBlock(address, cells);
}

int main() {
  int memorySize;
  while (std::scanf("%d", &memorySize) == 1) {
    std::vector<Program> programs;
    while (true) {
      int apply, cells, run;
      if (std::scanf("%d %d %d", &apply, &cells, &run) != 3) return 0;
      if (apply == 0 && cells == 0 && run == 0) break;
      programs.push_back({apply, cells, run});
    }
    nodeCount = 0;
    root = 0;
    insertBlock(0, memorySize);
    std::priority_queue<std::tuple<int, int, int>,
                        std::vector<std::tuple<int, int, int>>,
                        std::greater<std::tuple<int, int, int>>> releases;
    std::vector<Program> waiting;
    std::size_t head = 0;
    long long answer = 0;
    int queued = 0;
    std::size_t index = 0;
    while (index < programs.size() || !releases.empty() || head < waiting.size()) {
      long long time = LLONG_MAX;
      if (index < programs.size()) time = std::min(time, static_cast<long long>(programs[index].apply));
      if (!releases.empty()) time = std::min(time, static_cast<long long>(std::get<0>(releases.top())));
      while (!releases.empty() && std::get<0>(releases.top()) == time) {
        releaseBlock(std::get<1>(releases.top()), std::get<2>(releases.top()));
        releases.pop();
      }
      while (head < waiting.size()) {
        int address;
        if (!allocateCells(waiting[head].cells, address)) break;
        const long long finish = time + waiting[head].run;
        answer = std::max(answer, finish);
        releases.push({static_cast<int>(finish), address, waiting[head].cells});
        head++;
      }
      while (index < programs.size() && programs[index].apply == time) {
        int address;
        if (allocateCells(programs[index].cells, address)) {
          const long long finish = time + programs[index].run;
          answer = std::max(answer, finish);
          releases.push({static_cast<int>(finish), address, programs[index].cells});
        } else {
          waiting.push_back(programs[index]);
          queued++;
        }
        index++;
      }
    }
    std::printf("%lld\n%d\n", answer, queued);
  }
  return 0;
}

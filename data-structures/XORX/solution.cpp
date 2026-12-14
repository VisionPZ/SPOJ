#include <cstdio>

namespace {

constexpr int kMaxNodes = 200001 * 31 + 2;
int child[kMaxNodes][2];
int nodeCount;

void resetTrie() {
  nodeCount = 1;
  child[0][0] = 0;
  child[0][1] = 0;
}

void insertValue(int value) {
  int node = 0;
  for (int bit = 30; bit >= 0; --bit) {
    int branch = (value >> bit) & 1;
    int next = child[node][branch];
    if (next == 0) {
      next = nodeCount++;
      child[next][0] = 0;
      child[next][1] = 0;
      child[node][branch] = next;
    }
    node = next;
  }
}

int bestMatch(int value) {
  int node = 0;
  int result = 0;
  for (int bit = 30; bit >= 0; --bit) {
    int branch = (value >> bit) & 1;
    int chosen = branch ^ 1;
    int next = child[node][chosen];
    if (next == 0) {
      chosen = branch;
      next = child[node][chosen];
    }
    result = (result << 1) | chosen;
    node = next;
  }
  return result;
}

}

int main() {
  static char inputBuffer[1 << 20];
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    int x;
    if (std::scanf("%d%d", &elementCount, &x) != 2) return 0;
    resetTrie();
    insertValue(0);
    int prefix = 0;
    int bestScore = -1;
    int bestSubarray = 0;
    for (int index = 0; index < elementCount; ++index) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      prefix ^= value;
      int candidate = prefix ^ bestMatch(prefix ^ x);
      int score = candidate ^ x;
      if (score > bestScore) {
        bestScore = score;
        bestSubarray = candidate;
      }
      insertValue(prefix);
    }
    std::printf("%d\n", bestSubarray);
  }
  return 0;
}

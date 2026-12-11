#include <algorithm>
#include <cstdio>
#include <vector>

int treeSize;
std::vector<int> best;
std::vector<int> second;

void pull(int node) {
  int leftFirst = best[2 * node];
  int leftSecond = second[2 * node];
  int rightFirst = best[2 * node + 1];
  int rightSecond = second[2 * node + 1];
  best[node] = std::max(leftFirst, rightFirst);
  second[node] = std::max(std::min(leftFirst, rightFirst),
                         std::max(leftSecond, rightSecond));
}

void mergeInto(int &currentBest, int &currentSecond, int addBest,
               int addSecond) {
  if (addBest >= currentBest) {
    currentSecond = std::max(currentSecond, std::max(currentBest, addSecond));
    currentBest = addBest;
  } else {
    currentSecond =
        std::max(currentSecond, std::max(addBest, addSecond));
  }
}

int main() {
  static char inputBuffer[1 << 20];
  static char outputBuffer[1 << 20];
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  std::setvbuf(stdout, outputBuffer, _IOFBF, sizeof outputBuffer);
  int elementCount;
  if (std::scanf("%d", &elementCount) != 1) return 0;
  treeSize = 1;
  while (treeSize < elementCount) treeSize *= 2;
  best.assign(2 * treeSize, -1);
  second.assign(2 * treeSize, -1);
  for (int index = 0; index < elementCount; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    best[treeSize + index] = value;
  }
  for (int node = treeSize - 1; node >= 1; node--) pull(node);
  int operationCount;
  if (std::scanf("%d", &operationCount) != 1) return 0;
  while (operationCount--) {
    char operation;
    int first;
    int last;
    if (std::scanf(" %c %d %d", &operation, &first, &last) != 3) return 0;
    if (operation == 'U') {
      int node = treeSize + first - 1;
      best[node] = last;
      for (node /= 2; node >= 1; node /= 2) pull(node);
    } else {
      int left = treeSize + first - 1;
      int right = treeSize + last - 1;
      int currentBest = -1;
      int currentSecond = -1;
      while (left <= right) {
        if (left % 2 == 1) {
          mergeInto(currentBest, currentSecond, best[left], second[left]);
          left++;
        }
        if (right % 2 == 0) {
          mergeInto(currentBest, currentSecond, best[right], second[right]);
          right--;
        }
        left /= 2;
        right /= 2;
      }
      std::printf("%d\n", currentBest + currentSecond);
    }
  }
  return 0;
}

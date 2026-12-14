#include <algorithm>
#include <cstdio>

namespace {

const int MAXN = 100000;
const int MAXSIZE = 131072;

long long treeSum[2 * MAXSIZE];
long long treeMin[2 * MAXSIZE];
int treeSize;

char outputBuffer[2 * 1024 * 1024];
char inputBuffer[1 << 20];
int outputLength;

void appendNumber(long long value) {
  if (value < 0) {
    outputBuffer[outputLength++] = '-';
    value = -value;
  }
  char digits[20];
  int count = 0;
  do {
    digits[count++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (count > 0) {
    outputBuffer[outputLength++] = digits[--count];
  }
}

}

int main() {
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof(inputBuffer));
  int treeCount;
  if (std::scanf("%d", &treeCount) != 1) return 0;
  treeSize = 1;
  while (treeSize < treeCount) treeSize *= 2;
  for (int index = 0; index < treeCount; index++) {
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
    treeSum[treeSize + index] = value;
    treeMin[treeSize + index] = value;
  }
  for (int index = treeCount; index < treeSize; index++) {
    treeMin[treeSize + index] = (1LL << 62);
  }
  for (int node = treeSize - 1; node >= 1; node--) {
    treeSum[node] = treeSum[node * 2] + treeSum[node * 2 + 1];
    treeMin[node] = std::min(treeMin[node * 2], treeMin[node * 2 + 1]);
  }
  int eventCount;
  if (std::scanf("%d", &eventCount) != 1) return 0;
  char operation[8];
  for (int event = 0; event < eventCount; event++) {
    long long amount;
    int position;
    if (std::scanf("%7s %lld %d", operation, &amount, &position) != 3) return 0;
    if (operation[0] == 'C') {
      int left = static_cast<int>(amount) + treeSize;
      int right = position + 1 + treeSize;
      long long total = 0;
      long long lowest = (1LL << 62);
      while (left < right) {
        if (left & 1) {
          total += treeSum[left];
          lowest = std::min(lowest, treeMin[left]);
          left++;
        }
        if (right & 1) {
          right--;
          total += treeSum[right];
          lowest = std::min(lowest, treeMin[right]);
        }
        left >>= 1;
        right >>= 1;
      }
      appendNumber(total - lowest);
      outputBuffer[outputLength++] = '\n';
    } else {
      long long delta = operation[0] == 'E' ? -amount : amount;
      int node = position + treeSize;
      treeSum[node] += delta;
      treeMin[node] += delta;
      node >>= 1;
      while (node >= 1) {
        treeSum[node] = treeSum[node * 2] + treeSum[node * 2 + 1];
        treeMin[node] = std::min(treeMin[node * 2], treeMin[node * 2 + 1]);
        node >>= 1;
      }
    }
  }
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
  }
  return 0;
}

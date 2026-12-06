#include <vector>
#include <cstdio>
#include <cstring>

const int maxN = 20001;
int bit[maxN];
int totalCount;

void bitUpdate(int idx, int delta) {
  while (idx <= totalCount) {
    bit[idx] += delta;
    idx += idx & -idx;
  }
}

int bitPrefixSum(int idx) {
  int sum = 0;
  while (idx > 0) {
    sum += bit[idx];
    idx -= idx & -idx;
  }
  return sum;
}

int findKthFree(int k) {
  int low = 0, high = totalCount;
  while (high - low > 1) {
    int mid = (low + high) >> 1;
    if (bitPrefixSum(mid) >= k) {
      high = mid;
    } else {
      low = mid;
    }
  }
  return high;
}

int main() {
  char inputBuffer[1 << 20];
  size_t inputSize = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
  inputBuffer[inputSize] = 0;
  char* readPos = inputBuffer;

  int testCount = 0;
  while (*readPos < '0' || *readPos > '9') readPos++;
  while (*readPos >= '0' && *readPos <= '9') {
    testCount = testCount * 10 + (*readPos - '0');
    readPos++;
  }

  char outputBuffer[1 << 20];
  int outputPos = 0;

  for (int testIdx = 0; testIdx < testCount; testIdx++) {
    int cardCount = 0;
    while (*readPos < '0' || *readPos > '9') readPos++;
    while (*readPos >= '0' && *readPos <= '9') {
      cardCount = cardCount * 10 + (*readPos - '0');
      readPos++;
    }

    totalCount = cardCount;
    memset(bit, 0, sizeof(bit));
    for (int i = 1; i <= totalCount; i++) {
      bitUpdate(i, 1);
    }

    int remaining = totalCount;
    int ahead = 1;
    std::vector<int> answer(totalCount + 1);

    for (int cardValue = 1; cardValue <= totalCount; cardValue++) {
      ahead = (ahead + cardValue) % remaining;
      if (ahead == 0) ahead = remaining;
      remaining--;

      int position = findKthFree(ahead);
      answer[position] = cardValue;
      bitUpdate(position, -1);
    }

    for (int i = 1; i <= totalCount; i++) {
      int value = answer[i];
      char digits[6];
      int digitPos = 5;
      digits[digitPos--] = 0;
      while (value > 0) {
        digits[digitPos--] = (value % 10) + '0';
        value /= 10;
      }
      char* digitStart = digits + digitPos + 1;
      while (*digitStart) {
        outputBuffer[outputPos++] = *digitStart;
        digitStart++;
      }
      if (i < totalCount) {
        outputBuffer[outputPos++] = ' ';
      }
    }
    outputBuffer[outputPos++] = '\n';
  }

  fwrite(outputBuffer, 1, outputPos, stdout);
  return 0;
}
#include <cstdio>
#include <vector>
#include <string>
using namespace std;

static const long long infinityCost = (1LL << 60);
static const int bufferBytes = 1 << 18;

static char inputBuffer[bufferBytes];
static int inputLength = 0;
static int inputPos = 0;

static int nextChar() {
  if (inputPos >= inputLength) {
    inputLength = (int)fread(inputBuffer, 1, bufferBytes, stdin);
    inputPos = 0;
    if (inputLength == 0) return -1;
  }
  return inputBuffer[inputPos++];
}

static int nextInt() {
  int ch = nextChar();
  while (ch != -1 && (ch < '0' || ch > '9')) ch = nextChar();
  int value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + ch - 48;
    ch = nextChar();
  }
  return value;
}

int main() {
  int caseCount = nextInt();
  string outputBuffer;
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int elementCount = nextInt();
    int stride = elementCount + 2;
    vector<int> positionOf(elementCount + 1, 0);
    for (int index = 1; index <= elementCount; ++index) {
      int value = nextInt();
      positionOf[value] = index;
    }
    vector<int> beforeCount(stride * stride, 0);
    for (int value = 1; value <= elementCount; ++value) {
      int running = 0;
      int rowBase = value * stride;
      for (int boundary = 1; boundary <= elementCount; ++boundary) {
        if (positionOf[boundary] < positionOf[value]) ++running;
        beforeCount[rowBase + boundary] = running;
      }
    }
    vector<long long> bestCost(stride * stride, infinityCost);
    for (int value = 1; value <= elementCount; ++value) {
      bestCost[value * stride + value] = positionOf[value];
    }
    for (int span = 1; span < elementCount; ++span) {
      for (int low = 1; low <= elementCount - span + 1; ++low) {
        int high = low + span - 1;
        long long current = bestCost[low * stride + high];
        if (current >= infinityCost) continue;
        int stepNumber = span + 1;
        if (low > 1) {
          int value = low - 1;
          int rank = 1 + beforeCount[value * stride + low - 2] +
            (positionOf[value] - 1 - beforeCount[value * stride + high]);
          long long candidate = current + (long long)stepNumber * rank;
          int targetIndex = (low - 1) * stride + high;
          if (candidate < bestCost[targetIndex]) bestCost[targetIndex] = candidate;
        }
        if (high < elementCount) {
          int value = high + 1;
          int rank = 1 + beforeCount[value * stride + low - 1] +
            (positionOf[value] - 1 - beforeCount[value * stride + high + 1]);
          long long candidate = current + (long long)stepNumber * rank;
          int targetIndex = low * stride + high + 1;
          if (candidate < bestCost[targetIndex]) bestCost[targetIndex] = candidate;
        }
      }
    }
    char digits[32];
    long long answer = bestCost[stride + elementCount];
    int digitCount = 0;
    do { digits[digitCount++] = char('0' + answer % 10); answer /= 10; } while (answer > 0);
    while (digitCount > 0) outputBuffer.push_back(digits[--digitCount]);
    outputBuffer.push_back('\n');
    if ((int)outputBuffer.size() >= bufferBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  return 0;
}

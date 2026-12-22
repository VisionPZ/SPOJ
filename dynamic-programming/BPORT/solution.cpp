#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>
using namespace std;

static const int MOD = 1000000007;

static string inputData;
static int scanPos = 0;

static int nextInt() {
  int length = (int)inputData.size();
  while (scanPos < length && (inputData[scanPos] < '0' || inputData[scanPos] > '9'))
    ++scanPos;
  int value = 0;
  while (scanPos < length && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}

static long long powerMod(long long base, long long exponent) {
  long long result = 1;
  base %= MOD;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % MOD;
    base = base * base % MOD;
    exponent >>= 1;
  }
  return result;
}

static void appendInt(string &buffer, int value) {
  if (value == 0) {
    buffer.push_back('0');
    return;
  }
  char digits[16];
  int digitCount = 0;
  while (value > 0) {
    digits[digitCount++] = (char)('0' + value % 10);
    value /= 10;
  }
  while (digitCount > 0) buffer.push_back(digits[--digitCount]);
}

int main() {
  {
    char chunk[1 << 16];
    size_t got;
    while ((got = fread(chunk, 1, sizeof chunk, stdin)) > 0) inputData.append(chunk, got);
  }
  int testCount = nextInt();
  vector<int> gapLow;
  vector<int> gapHigh;
  vector<int> gapStart(testCount);
  vector<int> portCount(testCount);
  vector<int> totalDistance(testCount);
  for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
    int ports = nextInt();
    int distance = nextInt();
    portCount[caseIndex] = ports;
    totalDistance[caseIndex] = distance;
    gapStart[caseIndex] = (int)gapLow.size();
    for (int gapIndex = 0; gapIndex < ports; ++gapIndex) {
      gapLow.push_back(nextInt());
      gapHigh.push_back(nextInt());
    }
  }
  int maxFactorialIndex = 1;
  int maxExtra = 0;
  for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
    int ports = portCount[caseIndex];
    if (ports == 0) continue;
    long long sumLow = 0;
    long long sumHigh = 0;
    int start = gapStart[caseIndex];
    for (int gapIndex = 0; gapIndex < ports; ++gapIndex) {
      sumLow += gapLow[start + gapIndex];
      sumHigh += gapHigh[start + gapIndex];
    }
    long long extra = (long long)totalDistance[caseIndex] - sumLow;
    if (extra < 0 || extra > sumHigh - sumLow) continue;
    int needed = (int)extra + ports;
    if (needed > maxFactorialIndex) maxFactorialIndex = needed;
    if ((int)extra > maxExtra) maxExtra = (int)extra;
  }
  vector<int> factorial(maxFactorialIndex + 1);
  vector<int> inverseFactorial(maxFactorialIndex + 1);
  factorial[0] = 1;
  for (int index = 1; index <= maxFactorialIndex; ++index)
    factorial[index] = (int)((long long)factorial[index - 1] * index % MOD);
  inverseFactorial[maxFactorialIndex] = (int)powerMod(factorial[maxFactorialIndex], MOD - 2);
  for (int index = maxFactorialIndex - 1; index >= 0; --index)
    inverseFactorial[index] = (int)((long long)inverseFactorial[index + 1] * (index + 1) % MOD);

  vector<int> signCount(maxExtra + 1);
  string outputBuffer;
  for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
    int ports = portCount[caseIndex];
    int distance = totalDistance[caseIndex];
    if (ports == 0) {
      appendInt(outputBuffer, distance == 0 ? 1 : 0);
      outputBuffer.push_back('\n');
      continue;
    }
    int start = gapStart[caseIndex];
    long long sumLow = 0;
    long long sumHigh = 0;
    for (int gapIndex = 0; gapIndex < ports; ++gapIndex) {
      sumLow += gapLow[start + gapIndex];
      sumHigh += gapHigh[start + gapIndex];
    }
    long long extra = (long long)distance - sumLow;
    if (extra < 0 || extra > sumHigh - sumLow) {
      appendInt(outputBuffer, 0);
      outputBuffer.push_back('\n');
      continue;
    }
    int extraTarget = (int)extra;
    fill(signCount.begin(), signCount.begin() + extraTarget + 1, 0);
    signCount[0] = 1;
    int reach = 0;
    for (int gapIndex = 0; gapIndex < ports; ++gapIndex) {
      long long stepValue = (long long)gapHigh[start + gapIndex] - gapLow[start + gapIndex] + 1;
      if (stepValue > extraTarget) continue;
      int step = (int)stepValue;
      reach = min(extraTarget, reach + step);
      for (int sum = reach; sum >= step; --sum) signCount[sum] -= signCount[sum - step];
    }
    long long answer = 0;
    int chooseK = ports - 1;
    long long fixedFactor = inverseFactorial[chooseK];
    for (int shift = 0; shift <= extraTarget; ++shift) {
      int coefficient = signCount[shift];
      if (coefficient == 0) continue;
      int top = extraTarget - shift + chooseK;
      long long term = (long long)factorial[top] * fixedFactor % MOD *
                       inverseFactorial[top - chooseK] % MOD;
      answer = (answer + (long long)coefficient * term) % MOD;
    }
    if (answer < 0) answer += MOD;
    appendInt(outputBuffer, (int)answer);
    outputBuffer.push_back('\n');
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  return 0;
}

#include <cstdio>
#include <vector>

namespace {

std::vector<char> inputBuffer;
int inputLength = 0;
int inputPosition = 0;

void readAllInput() {
  const size_t chunk = 1 << 20;
  for (;;) {
    size_t oldSize = inputBuffer.size();
    inputBuffer.resize(oldSize + chunk);
    size_t got = std::fread(inputBuffer.data() + oldSize, 1, chunk, stdin);
    inputBuffer.resize(oldSize + got);
    if (got < chunk) break;
  }
}

int readInt() {
  while (inputPosition < inputLength &&
         (inputBuffer[inputPosition] < '0' || inputBuffer[inputPosition] > '9') &&
         inputBuffer[inputPosition] != '-') {
    inputPosition++;
  }
  bool negative = false;
  if (inputPosition < inputLength && inputBuffer[inputPosition] == '-') {
    negative = true;
    inputPosition++;
  }
  int value = 0;
  while (inputPosition < inputLength && inputBuffer[inputPosition] >= '0' &&
         inputBuffer[inputPosition] <= '9') {
    value = value * 10 + (inputBuffer[inputPosition] - '0');
    inputPosition++;
  }
  return negative ? -value : value;
}

char readKind() {
  while (inputPosition < inputLength && inputBuffer[inputPosition] <= ' ') {
    inputPosition++;
  }
  if (inputPosition >= inputLength) return 0;
  return inputBuffer[inputPosition++];
}

char outputBuffer[1 << 16];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void writeValue(long long value) {
  if (value < 0) {
    outputBuffer[outputLength++] = '-';
    value = -value;
  }
  char digits[20];
  int digitCount = 0;
  do {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (digitCount > 0) {
    outputBuffer[outputLength++] = digits[--digitCount];
  }
  outputBuffer[outputLength++] = '\n';
  if (outputLength > (1 << 15)) flushOutput();
}

std::vector<int> leftChild;
std::vector<int> rightChild;
std::vector<int> lazyTag;
std::vector<long long> subtreeSum;
std::vector<long long> values;
std::vector<int> roots;

int newNode() {
  leftChild.push_back(0);
  rightChild.push_back(0);
  lazyTag.push_back(0);
  subtreeSum.push_back(0);
  return static_cast<int>(leftChild.size()) - 1;
}

int cloneNode(int node) {
  leftChild.push_back(leftChild[node]);
  rightChild.push_back(rightChild[node]);
  lazyTag.push_back(lazyTag[node]);
  subtreeSum.push_back(subtreeSum[node]);
  return static_cast<int>(leftChild.size()) - 1;
}

int buildTree(int left, int right) {
  int node = newNode();
  if (left == right) {
    subtreeSum[node] = values[left];
    return node;
  }
  int middle = (left + right) >> 1;
  leftChild[node] = buildTree(left, middle);
  rightChild[node] = buildTree(middle + 1, right);
  subtreeSum[node] = subtreeSum[leftChild[node]] + subtreeSum[rightChild[node]];
  return node;
}

int updateTree(int node, int left, int right, int queryLeft, int queryRight, int delta) {
  int copy = cloneNode(node);
  if (queryLeft <= left && right <= queryRight) {
    lazyTag[copy] += delta;
    subtreeSum[copy] += static_cast<long long>(delta) * (right - left + 1);
    return copy;
  }
  int middle = (left + right) >> 1;
  if (queryLeft <= middle) {
    leftChild[copy] = updateTree(leftChild[node], left, middle, queryLeft, queryRight, delta);
  }
  if (queryRight > middle) {
    rightChild[copy] = updateTree(rightChild[node], middle + 1, right, queryLeft, queryRight, delta);
  }
  subtreeSum[copy] = subtreeSum[leftChild[copy]] + subtreeSum[rightChild[copy]] +
                     static_cast<long long>(lazyTag[copy]) * (right - left + 1);
  return copy;
}

long long queryTree(int node, int left, int right, int queryLeft, int queryRight, long long carry) {
  if (queryLeft <= left && right <= queryRight) {
    return subtreeSum[node] + carry * (right - left + 1);
  }
  int middle = (left + right) >> 1;
  long long result = 0;
  long long childCarry = carry + lazyTag[node];
  if (queryLeft <= middle) {
    result += queryTree(leftChild[node], left, middle, queryLeft, queryRight, childCarry);
  }
  if (queryRight > middle) {
    result += queryTree(rightChild[node], middle + 1, right, queryLeft, queryRight, childCarry);
  }
  return result;
}

}

int main() {
  readAllInput();
  inputLength = static_cast<int>(inputBuffer.size());
  if (inputLength == 0) return 0;
  int elementCount = readInt();
  int operationCount = readInt();
  if (elementCount <= 0) return 0;
  values.assign(elementCount + 1, 0);
  for (int index = 1; index <= elementCount; index++) {
    values[index] = readInt();
  }
  size_t nodeReserve = static_cast<size_t>(2) * elementCount +
                       static_cast<size_t>(operationCount + 1) * 80 + 16;
  leftChild.reserve(nodeReserve);
  rightChild.reserve(nodeReserve);
  lazyTag.reserve(nodeReserve);
  subtreeSum.reserve(nodeReserve);
  leftChild.push_back(0);
  rightChild.push_back(0);
  lazyTag.push_back(0);
  subtreeSum.push_back(0);
  int root = buildTree(1, elementCount);
  roots.assign(operationCount + 1, 0);
  roots[0] = root;
  int currentTime = 0;
  for (int operation = 0; operation < operationCount; operation++) {
    char kind = readKind();
    if (kind == 'C') {
      int from = readInt();
      int to = readInt();
      int delta = readInt();
      currentTime++;
      roots[currentTime] = updateTree(roots[currentTime - 1], 1, elementCount, from, to, delta);
    } else if (kind == 'Q') {
      int from = readInt();
      int to = readInt();
      writeValue(queryTree(roots[currentTime], 1, elementCount, from, to, 0));
    } else if (kind == 'H') {
      int from = readInt();
      int to = readInt();
      int moment = readInt();
      writeValue(queryTree(roots[moment], 1, elementCount, from, to, 0));
    } else if (kind == 'B') {
      currentTime = readInt();
    }
  }
  flushOutput();
  return 0;
}

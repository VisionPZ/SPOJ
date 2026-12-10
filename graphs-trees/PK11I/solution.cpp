#pragma GCC optimize("O3")
#include <cstdio>

namespace {

constexpr int kMaxNodes = 20005;
constexpr int kMaxArcs = 2 * kMaxNodes + 8;
constexpr int kInputCapacity = 1 << 26;
constexpr int kOutputCapacity = 1 << 17;

int edgeWeight[kMaxNodes];
int headEdge[kMaxNodes];
int edgeTarget[kMaxArcs];
int edgeLink[kMaxArcs];
unsigned char edgeDownward[kMaxArcs];
int parentNode[kMaxNodes];
unsigned char parentDownward[kMaxNodes];
int visitOrder[kMaxNodes];
int dpExcluded[kMaxNodes];
int dpIncluded[kMaxNodes];

char inputBytes[kInputCapacity];
char outputBytes[kOutputCapacity];
int inputLength;
int scanPosition;
int outputLength;

int nextInteger() {
  while (scanPosition < inputLength) {
    char symbol = inputBytes[scanPosition];
    if (symbol >= '0' && symbol <= '9') {
      break;
    }
    ++scanPosition;
  }
  int value = 0;
  while (scanPosition < inputLength) {
    char symbol = inputBytes[scanPosition];
    if (symbol < '0' || symbol > '9') {
      break;
    }
    value = value * 10 + (symbol - '0');
    ++scanPosition;
  }
  return value;
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBytes, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void appendCharacter(char symbol) {
  if (outputLength == kOutputCapacity) {
    flushOutput();
  }
  outputBytes[outputLength] = symbol;
  ++outputLength;
}

void appendInteger(int value) {
  char digits[12];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount] = '0';
    ++digitCount;
  }
  while (value > 0) {
    digits[digitCount] = static_cast<char>('0' + value % 10);
    ++digitCount;
    value /= 10;
  }
  while (digitCount > 0) {
    --digitCount;
    appendCharacter(digits[digitCount]);
  }
}

void appendText(const char* text) {
  for (int index = 0; text[index] != '\0'; ++index) {
    appendCharacter(text[index]);
  }
}

int better(int first, int second) {
  return first > second ? first : second;
}

}

int main() {
  std::size_t total = 0;
  while (total < static_cast<std::size_t>(kInputCapacity)) {
    std::size_t got = std::fread(inputBytes + total, 1,
                                 static_cast<std::size_t>(kInputCapacity) - total,
                                 stdin);
    if (got == 0) {
      break;
    }
    total += got;
  }
  inputLength = static_cast<int>(total);
  scanPosition = 0;
  outputLength = 0;
  int caseCount = nextInteger();
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int nodeCount = nextInteger();
    int edgeCount = nodeCount - 1;
    for (int node = 0; node < nodeCount; ++node) {
      edgeWeight[node] = 0;
      headEdge[node] = -1;
      parentNode[node] = -1;
    }
    int arcCount = 0;
    for (int edge = 0; edge < edgeCount; ++edge) {
      int fromNode = nextInteger();
      int toNode = nextInteger();
      --edgeWeight[fromNode];
      ++edgeWeight[toNode];
      edgeTarget[arcCount] = toNode;
      edgeDownward[arcCount] = 1;
      edgeLink[arcCount] = headEdge[fromNode];
      headEdge[fromNode] = arcCount;
      ++arcCount;
      edgeTarget[arcCount] = fromNode;
      edgeDownward[arcCount] = 0;
      edgeLink[arcCount] = headEdge[toNode];
      headEdge[toNode] = arcCount;
      ++arcCount;
    }
    parentNode[0] = 0;
    visitOrder[0] = 0;
    int orderCount = 1;
    for (int scan = 0; scan < orderCount; ++scan) {
      int node = visitOrder[scan];
      for (int arc = headEdge[node]; arc >= 0; arc = edgeLink[arc]) {
        int other = edgeTarget[arc];
        if (parentNode[other] < 0) {
          parentNode[other] = node;
          parentDownward[other] = edgeDownward[arc];
          visitOrder[orderCount] = other;
          ++orderCount;
        }
      }
    }
    for (int position = orderCount - 1; position >= 0; --position) {
      int node = visitOrder[position];
      int excluded = 0;
      int included = edgeWeight[node];
      for (int arc = headEdge[node]; arc >= 0; arc = edgeLink[arc]) {
        int other = edgeTarget[arc];
        if (parentNode[other] != node) {
          continue;
        }
        if (edgeDownward[arc]) {
          excluded += better(dpExcluded[other], dpIncluded[other]);
          included += dpIncluded[other];
        } else {
          excluded += dpExcluded[other];
          included += better(dpExcluded[other], dpIncluded[other]);
        }
      }
      dpExcluded[node] = excluded;
      dpIncluded[node] = included;
    }
    int answer = better(dpExcluded[0], dpIncluded[0]);
    appendText("Case ");
    appendInteger(caseIndex);
    appendText(": ");
    appendInteger(answer);
    appendCharacter('\n');
  }
  flushOutput();
  return 0;
}

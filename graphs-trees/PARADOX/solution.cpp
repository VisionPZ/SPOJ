#include <cstdio>

namespace {

constexpr int kBufferSize = 1 << 20;
char buffer[kBufferSize];
int bufferLength = 0;
int bufferPosition = 0;

int current() {
  if (bufferPosition == bufferLength) {
    bufferLength = static_cast<int>(std::fread(buffer, 1, kBufferSize, stdin));
    bufferPosition = 0;
    if (bufferLength == 0) return -1;
  }
  return static_cast<unsigned char>(buffer[bufferPosition]);
}

void advance() { bufferPosition++; }

int readInt() {
  int symbol = current();
  while (symbol <= ' ') {
    if (symbol < 0) return 0;
    advance();
    symbol = current();
  }
  int value = 0;
  while (symbol >= '0' && symbol <= '9') {
    value = value * 10 + (symbol - '0');
    advance();
    symbol = current();
  }
  return value;
}

int readWeight() {
  int symbol = current();
  while (symbol <= ' ') {
    if (symbol < 0) return -1;
    advance();
    symbol = current();
  }
  int weight = symbol == 'f' ? 1 : 0;
  while (symbol > ' ') {
    advance();
    symbol = current();
  }
  return weight;
}

int parent[101];
int depth[101];
int parity[101];

int find(int node) {
  if (parent[node] != node) {
    int root = find(parent[node]);
    parity[node] ^= parity[parent[node]];
    parent[node] = root;
  }
  return parent[node];
}

bool unite(int first, int second, int weight) {
  int rootFirst = find(first);
  int parityFirst = parity[first];
  int rootSecond = find(second);
  int paritySecond = parity[second];
  if (rootFirst == rootSecond) return (parityFirst ^ paritySecond) == weight;
  int combined = parityFirst ^ paritySecond ^ weight;
  if (depth[rootFirst] < depth[rootSecond]) {
    parent[rootFirst] = rootSecond;
    parity[rootFirst] = combined;
  } else {
    parent[rootSecond] = rootFirst;
    parity[rootSecond] = combined;
    if (depth[rootFirst] == depth[rootSecond]) depth[rootFirst]++;
  }
  return true;
}

}

int main() {
  int statementCount = readInt();
  while (statementCount != 0) {
    if (statementCount < 0 || statementCount > 100) return 0;
    for (int index = 1; index <= statementCount; index++) {
      parent[index] = index;
      depth[index] = 0;
      parity[index] = 0;
    }
    bool paradox = false;
    for (int index = 1; index <= statementCount; index++) {
      int target = readInt();
      int weight = readWeight();
      if (target < 1 || target > statementCount || weight < 0) return 0;
      if (!unite(index, target, weight)) paradox = true;
    }
    std::printf("%s\n", paradox ? "PARADOX" : "NOT PARADOX");
    statementCount = readInt();
  }
  return 0;
}

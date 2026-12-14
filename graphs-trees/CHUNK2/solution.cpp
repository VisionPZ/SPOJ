#include <cstdio>

namespace {

const int maximumGirls = 100000;
const int sieveLimit = 1400000;
const int inputBufferBytes = 1 << 16;
const int outputBufferBytes = 1 << 12;

int parent[maximumGirls + 1];
int groupSize[maximumGirls + 1];
int primes[maximumGirls + 1];
int primeCount = 0;

void buildPrimeTable() {
  static bool composite[sieveLimit + 1];
  for (int value = 2; value <= sieveLimit; ++value) {
    if (composite[value]) continue;
    primes[primeCount++] = value;
    if (primeCount == maximumGirls) return;
    if (value <= sieveLimit / value) {
      for (int multiple = value * value; multiple <= sieveLimit; multiple += value) {
        composite[multiple] = true;
      }
    }
  }
}

int findRoot(int node) {
  int root = node;
  while (parent[root] != root) root = parent[root];
  while (parent[node] != root) {
    int next = parent[node];
    parent[node] = root;
    node = next;
  }
  return root;
}

class FastInput {
 public:
  int readInt() {
    int byte = readByte();
    while (byte != -1 && (byte < '0' || byte > '9')) byte = readByte();
    if (byte == -1) return -1;
    int value = 0;
    while (byte >= '0' && byte <= '9') {
      value = value * 10 + (byte - '0');
      byte = readByte();
    }
    return value;
  }

 private:
  int readByte() {
    if (position == length) {
      length = static_cast<int>(std::fread(buffer, 1, inputBufferBytes, stdin));
      position = 0;
      if (length <= 0) return -1;
    }
    return static_cast<unsigned char>(buffer[position++]);
  }

  char buffer[inputBufferBytes];
  int length = 0;
  int position = 0;
};

class FastOutput {
 public:
  ~FastOutput() { flush(); }

  void writeInt(int value) {
    if (value < 0) {
      append('-');
      value = -value;
    }
    if (value == 0) {
      append('0');
    } else {
      char digits[12];
      int digitCount = 0;
      while (value > 0) {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
      }
      while (digitCount > 0) append(digits[--digitCount]);
    }
    append('\n');
  }

 private:
  void append(char character) {
    if (length == outputBufferBytes) flush();
    buffer[length++] = character;
  }

  void flush() {
    if (length > 0) {
      std::fwrite(buffer, 1, length, stdout);
      length = 0;
    }
  }

  char buffer[outputBufferBytes];
  int length = 0;
};

}

int main() {
  buildPrimeTable();
  FastInput input;
  FastOutput output;
  int testCount = input.readInt();
  if (testCount < 0) return 0;
  for (int test = 0; test < testCount; ++test) {
    int girlCount = input.readInt();
    int edgeCount = input.readInt();
    if (girlCount < 1 || girlCount > maximumGirls || edgeCount < 0) break;
    for (int girl = 1; girl <= girlCount; ++girl) {
      parent[girl] = girl;
      groupSize[girl] = 1;
    }
    int largestGroup = 1;
    for (int edge = 0; edge < edgeCount; ++edge) {
      int first = input.readInt();
      int second = input.readInt();
      if (first < 1 || second < 1) break;
      int firstRoot = findRoot(first);
      int secondRoot = findRoot(second);
      if (firstRoot == secondRoot) continue;
      if (groupSize[firstRoot] < groupSize[secondRoot]) {
        int swap = firstRoot;
        firstRoot = secondRoot;
        secondRoot = swap;
      }
      parent[secondRoot] = firstRoot;
      groupSize[firstRoot] += groupSize[secondRoot];
      if (groupSize[firstRoot] > largestGroup) largestGroup = groupSize[firstRoot];
    }
    if (edgeCount == 0) {
      output.writeInt(-1);
    } else {
      output.writeInt(primes[largestGroup - 1]);
    }
  }
  return 0;
}

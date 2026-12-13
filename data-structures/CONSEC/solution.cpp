#include <cstdio>

namespace {

constexpr int MAXN = 200000;
constexpr int MAXQ = 100000;

char text[MAXN + 1];
int queryType[MAXQ];
int queryIndex[MAXQ];
int answer[MAXQ];
int parent[MAXN];
int componentSize[MAXN];
bool active[MAXN];

char inputBuffer[1 << 20];
int inputLength = 0;
int inputPosition = 0;

bool refill() {
  inputLength = static_cast<int>(fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
  inputPosition = 0;
  return inputLength > 0;
}

int nextChar() {
  if (inputPosition == inputLength && !refill()) return -1;
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

int nextInt() {
  int c = nextChar();
  while (c != -1 && (c < '0' || c > '9')) c = nextChar();
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = nextChar();
  }
  return value;
}

int nextString(char* target) {
  int c = nextChar();
  while (c != -1 && (c < 'A' || c > 'Z')) c = nextChar();
  int length = 0;
  while (c >= 'A' && c <= 'Z') {
    target[length++] = static_cast<char>(c);
    c = nextChar();
  }
  target[length] = '\0';
  return length;
}

int findRoot(int node) {
  while (parent[node] != node) {
    parent[node] = parent[parent[node]];
    node = parent[node];
  }
  return node;
}

void join(int first, int second) {
  first = findRoot(first);
  second = findRoot(second);
  if (first == second) return;
  if (componentSize[first] < componentSize[second]) {
    int swap = first;
    first = second;
    second = swap;
  }
  parent[second] = first;
  componentSize[first] += componentSize[second];
}

char outputBuffer[1 << 16];
int outputPosition = 0;

void flushOutput() {
  if (outputPosition > 0) {
    fwrite(outputBuffer, 1, outputPosition, stdout);
    outputPosition = 0;
  }
}

void writeChar(char c) {
  if (outputPosition == static_cast<int>(sizeof(outputBuffer))) flushOutput();
  outputBuffer[outputPosition++] = c;
}

void writeInt(int value) {
  char digits[12];
  int count = 0;
  if (value == 0) digits[count++] = '0';
  while (value > 0) {
    digits[count++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (count > 0) writeChar(digits[--count]);
}

void writeText(const char* source) {
  while (*source != '\0') writeChar(*source++);
}

}
int main() {
  int testCount = nextInt();
  for (int test = 1; test <= testCount; test++) {
    int length = nextString(text);
    if (length <= 0) break;
    int queryCount = nextInt();
    for (int k = 0; k < queryCount; k++) {
      queryType[k] = nextInt();
      queryIndex[k] = nextInt();
    }
    for (int i = 0; i < length; i++) {
      parent[i] = i;
      componentSize[i] = 1;
      active[i] = true;
    }
    for (int k = 0; k < queryCount; k++) {
      if (queryType[k] == 2) active[queryIndex[k]] = false;
    }
    for (int i = 0; i + 1 < length; i++) {
      if (active[i] && active[i + 1] && text[i] == text[i + 1]) join(i, i + 1);
    }
    for (int k = queryCount - 1; k >= 0; k--) {
      int position = queryIndex[k];
      if (queryType[k] == 2) {
        active[position] = true;
        if (position > 0 && active[position - 1] && text[position - 1] == text[position]) {
          join(position, position - 1);
        }
        if (position + 1 < length && active[position + 1] && text[position + 1] == text[position]) {
          join(position, position + 1);
        }
      } else {
        answer[k] = componentSize[findRoot(position)];
      }
    }
    writeText("Case ");
    writeInt(test);
    writeText(":\n");
    for (int k = 0; k < queryCount; k++) {
      if (queryType[k] == 1) {
        writeInt(answer[k]);
        writeChar('\n');
      }
    }
  }
  flushOutput();
  return 0;
}

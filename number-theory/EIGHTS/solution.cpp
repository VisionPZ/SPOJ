#include <cstdio>
#include <cstdint>

static const int64_t firstMatch = 192;
static const int64_t stepStride = 250;
static const int inputBufferSize = 1 << 20;
static const int outputBufferSize = 1 << 17;

struct Scanner {
  char *buf;
  int pos;
  int len;

  Scanner() {
    buf = new char[inputBufferSize];
    pos = 0;
    len = fread(buf, 1, inputBufferSize, stdin);
  }

  ~Scanner() { delete[] buf; }

  int64_t nextInt64() {
    while (pos < len && buf[pos] <= ' ') pos = pos + 1;
    int64_t value = 0;
    while (pos < len && buf[pos] >= '0' && buf[pos] <= '9') {
      value = value * 10 + (buf[pos] - '0');
      pos = pos + 1;
    }
    return value;
  }
};

struct Writer {
  char *buf;
  int pos;

  Writer() {
    buf = new char[outputBufferSize];
    pos = 0;
  }

  ~Writer() {
    flush();
    delete[] buf;
  }

  void flush() {
    if (pos > 0) {
      fwrite(buf, 1, pos, stdout);
      pos = 0;
    }
  }

  void writeInt64(int64_t v) {
    if (v == 0) {
      buf[pos++] = '0';
      return;
    }
    char tmp[20];
    int tmpPos = 20;
    while (v > 0) {
      tmp[--tmpPos] = '0' + (v % 10);
      v = v / 10;
    }
    while (tmpPos < 20) {
      buf[pos++] = tmp[tmpPos++];
      if (pos >= outputBufferSize) flush();
    }
  }

  void writeChar(char c) {
    buf[pos++] = c;
    if (pos >= outputBufferSize) flush();
  }
};

int main() {
  Scanner sc;
  Writer wr;
  int caseCount = (int)sc.nextInt64();
  for (int i = 0; i < caseCount; i++) {
    int64_t rankIndex = sc.nextInt64();
    int64_t answer = firstMatch + (rankIndex - 1) * stepStride;
    wr.writeInt64(answer);
    wr.writeChar('\n');
  }
  return 0;
}
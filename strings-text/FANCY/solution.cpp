#include <cstdio>

namespace {

constexpr int kBufferSize = 1 << 16;
constexpr int kTokenSize = 1 << 16;

char buffer[kBufferSize];
int position = 0;
int length = 0;

int readByte() {
  if (position == length) {
    length = static_cast<int>(std::fread(buffer, 1, kBufferSize, stdin));
    position = 0;
    if (length == 0) return -1;
  }
  return buffer[position++];
}

bool readToken(char *token) {
  int value = readByte();
  while (value != -1 && value <= ' ') value = readByte();
  if (value == -1) return false;
  int size = 0;
  while (value > ' ') {
    if (size + 1 < kTokenSize) token[size++] = static_cast<char>(value);
    value = readByte();
  }
  token[size] = '\0';
  return true;
}

}

int main() {
  char token[kTokenSize];
  if (!readToken(token)) return 0;
  int caseCount = 0;
  for (int index = 0; token[index] != '\0'; ++index) {
    caseCount = caseCount * 10 + (token[index] - '0');
  }
  long long answer = 1;
  while (caseCount-- > 0) {
    if (readToken(token)) {
      answer = 1;
      for (int index = 1; token[index] != '\0'; ++index) {
        if (token[index] == token[index - 1]) answer *= 2;
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}

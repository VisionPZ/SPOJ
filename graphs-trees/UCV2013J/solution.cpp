#include <cstdio>

namespace {

class Input {
 public:
  bool next(int &value) {
    int character = skip();
    if (character < 0) return false;
    value = 0;
    while (character >= '0') {
      value = value * 10 + (character - '0');
      character = advance();
    }
    return true;
  }

 private:
  int advance() {
    if (position == length) {
      length = std::fread(buffer, 1, sizeof buffer, stdin);
      position = 0;
      if (length == 0) return -1;
    }
    return buffer[position++];
  }

  int skip() {
    int character = advance();
    while (character >= 0 && character <= ' ') character = advance();
    return character;
  }

  char buffer[1 << 16];
  std::size_t position = 0;
  std::size_t length = 0;
};

}

int main() {
  Input input;
  int nodeCount;
  while (input.next(nodeCount) && nodeCount != 0) {
    long long leafTotal = 0;
    for (int index = 1; index <= nodeCount; index++) {
      int valence;
      if (!input.next(valence)) return 0;
      if (index * 2 > nodeCount) leafTotal += valence;
    }
    std::printf("%lld\n", leafTotal);
  }
  return 0;
}

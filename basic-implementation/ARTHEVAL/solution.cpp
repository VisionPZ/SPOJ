#include <cstdio>
#include <string>
#include <vector>

struct Frame {
  long long value;
  char pending;
};

static long long evaluate(const std::string &expression) {
  std::vector<Frame> stack;
  stack.push_back({0, 0});
  for (char token : expression) {
    if (token == '(') {
      stack.push_back({0, 0});
      continue;
    }
    if (token == ')') {
      Frame inner = stack.back();
      stack.pop_back();
      Frame &outer = stack.back();
      switch (outer.pending) {
        case '+': outer.value += inner.value; break;
        case '-': outer.value -= inner.value; break;
        case '*': outer.value *= inner.value; break;
        default: outer.value = inner.value; break;
      }
      outer.pending = 0;
      continue;
    }
    Frame &frame = stack.back();
    if (token == '+' || token == '-' || token == '*') {
      frame.pending = token;
      continue;
    }
    long long digit = token - '0';
    switch (frame.pending) {
      case '+': frame.value += digit; break;
      case '-': frame.value -= digit; break;
      case '*': frame.value *= digit; break;
      default: frame.value = digit; break;
    }
    frame.pending = 0;
  }
  return stack.back().value;
}

int main() {
  std::string line;
  int ch;
  while ((ch = std::getchar()) != EOF) {
    if (ch == '\n') {
      if (!line.empty()) {
        std::printf("%lld\n", evaluate(line));
        line.clear();
      }
      continue;
    }
    if (ch == '\r' || ch == ' ' || ch == '\t') continue;
    line.push_back(static_cast<char>(ch));
  }
  if (!line.empty()) std::printf("%lld\n", evaluate(line));
  return 0;
}

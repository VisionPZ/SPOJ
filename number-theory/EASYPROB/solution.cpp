#include <cstdio>
#include <string>

static std::string exponentForm(int exponent);

static std::string term(int exponent) {
  if (exponent == 1) return "2";
  if (exponent == 0) return "2(0)";
  return "2(" + exponentForm(exponent) + ")";
}

static std::string exponentForm(int exponent) {
  std::string result;
  bool first = true;
  for (int bit = 30; bit >= 0; bit--) {
    if (!(exponent & (1 << bit))) continue;
    if (!first) result += "+";
    first = false;
    result += term(bit);
  }
  return result;
}

int main() {
  static const int values[] = {137, 1315, 73, 136, 255, 1384, 16385};
  for (const int value : values) {
    std::printf("%d=%s\n", value, exponentForm(value).c_str());
  }
  return 0;
}

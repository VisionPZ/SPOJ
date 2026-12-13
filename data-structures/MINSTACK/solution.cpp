#include <cstdio>
#include <string>

int main() {
  int operationCount;
  if (std::scanf("%d", &operationCount) != 1) return 0;
  const int capacity = 1000000;
  static int values[capacity];
  static int minima[capacity];
  int depth = 0;
  char operation[16];
  std::string output;
  output.reserve(12 * 1024 * 1024);
  for (int index = 0; index < operationCount; index++) {
    if (std::scanf("%15s", operation) != 1) return 0;
    if (operation[0] == 'P' && operation[1] == 'U') {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      values[depth] = value;
      minima[depth] = depth == 0 || value < minima[depth - 1] ? value : minima[depth - 1];
      depth++;
    } else if (operation[0] == 'P') {
      if (depth == 0) {
        output += "EMPTY\n";
      } else {
        depth--;
      }
    } else if (depth == 0) {
      output += "EMPTY\n";
    } else {
      output += std::to_string(minima[depth - 1]);
      output += '\n';
    }
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}

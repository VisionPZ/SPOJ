#include <algorithm>
#include <cctype>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  std::string input;
  char buffer[1 << 16];
  std::size_t got = 0;
  while ((got = std::fread(buffer, 1, sizeof(buffer), stdin)) > 0)
    input.append(buffer, got);
  std::size_t position = 0;
  while (position < input.size() &&
         std::isspace(static_cast<unsigned char>(input[position])))
    position++;
  int testCount = 0;
  while (position < input.size() &&
         std::isdigit(static_cast<unsigned char>(input[position]))) {
    testCount = testCount * 10 + (input[position] - '0');
    position++;
  }
  while (position < input.size() && input[position] != '\n') position++;
  if (position < input.size()) position++;
  std::string output;
  for (int test = 0; test < testCount; test++) {
    std::size_t end = position;
    while (end < input.size() && input[end] != '\n') end++;
    std::vector<std::string> tokens;
    std::size_t scan = position;
    while (scan < end) {
      while (scan < end && std::isspace(static_cast<unsigned char>(input[scan])))
        scan++;
      std::size_t start = scan;
      while (scan < end && !std::isspace(static_cast<unsigned char>(input[scan])))
        scan++;
      if (scan > start) tokens.push_back(input.substr(start, scan - start));
    }
    std::sort(tokens.begin(), tokens.end());
    tokens.erase(std::unique(tokens.begin(), tokens.end()), tokens.end());
    output += std::to_string(tokens.size());
    output += '\n';
    position = end < input.size() ? end + 1 : end;
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}

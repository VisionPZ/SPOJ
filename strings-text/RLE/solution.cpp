#include <iostream>
#include <string>

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  std::string line;
  while (std::getline(std::cin, line)) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    std::string encoded;
    encoded.reserve(line.size());
    std::size_t index = 0;
    while (index < line.size()) {
      std::size_t end = index;
      while (end < line.size() && line[end] == line[index]) ++end;
      const std::size_t count = end - index;
      const std::string run =
          std::to_string(count) + "!" + std::string(1, line[index]);
      if (run.size() < count) {
        encoded += run;
      } else {
        encoded.append(count, line[index]);
      }
      index = end;
    }
    std::cout << encoded << '\n';
  }
  return 0;
}

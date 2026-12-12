#include <algorithm>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  std::string first;
  std::string second;
  std::string output;
  while (std::getline(std::cin, first)) {
    if (!first.empty() && first.back() == '\r') first.pop_back();
    if (!first.empty() && first.front() == '#') break;
    if (!std::getline(std::cin, second)) break;
    if (!second.empty() && second.back() == '\r') second.pop_back();
    const int firstLength = static_cast<int>(first.size());
    const int secondLength = static_cast<int>(second.size());
    std::vector<int> previous(secondLength + 1, 0);
    std::vector<int> current(secondLength + 1, 0);
    for (int i = 1; i <= firstLength; ++i) {
      const char symbol = first[i - 1];
      current[0] = 0;
      for (int j = 1; j <= secondLength; ++j) {
        if (symbol == second[j - 1]) {
          current[j] = previous[j - 1] + 1;
        } else {
          current[j] = std::max(previous[j], current[j - 1]);
        }
      }
      std::swap(previous, current);
    }
    const int common = previous[secondLength];
    const long long cost =
        15LL * (firstLength - common) + 30LL * (secondLength - common);
    output += std::to_string(cost);
    output.push_back('\n');
  }
  std::fputs(output.c_str(), stdout);
  return 0;
}

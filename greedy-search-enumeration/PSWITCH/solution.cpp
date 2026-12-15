#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int n = 0;
  if (std::scanf("%d", &n) != 1) return 0;
  int counter = 0;
  if (std::scanf("%d", &counter) != 1) return 0;
  std::vector<char> requiredOn(static_cast<size_t>(n) + 1, 0);
  std::vector<char> requiredOff(static_cast<size_t>(n) + 1, 0);
  int value = 0;
  while (std::scanf("%d", &value) == 1 && value != -1) {
    if (value >= 1 && value <= n) requiredOn[static_cast<size_t>(value)] = 1;
  }
  while (std::scanf("%d", &value) == 1 && value != -1) {
    if (value >= 1 && value <= n) requiredOff[static_cast<size_t>(value)] = 1;
  }
  std::vector<std::string> answers;
  for (int mask = 0; mask < 16; mask++) {
    int presses = __builtin_popcount(static_cast<unsigned>(mask));
    if (presses > counter || ((counter - presses) & 1) != 0) continue;
    std::string lamps(static_cast<size_t>(n), '0');
    for (int index = 1; index <= n; index++) {
      int on = 1;
      if (mask & 1) on ^= 1;
      if ((mask & 2) && (index & 1)) on ^= 1;
      if ((mask & 4) && !(index & 1)) on ^= 1;
      if ((mask & 8) && (index - 1) % 3 == 0) on ^= 1;
      lamps[static_cast<size_t>(index - 1)] = on ? '1' : '0';
    }
    bool fits = true;
    for (int index = 1; index <= n && fits; index++) {
      if (requiredOn[static_cast<size_t>(index)] && lamps[static_cast<size_t>(index - 1)] != '1') fits = false;
      if (requiredOff[static_cast<size_t>(index)] && lamps[static_cast<size_t>(index - 1)] != '0') fits = false;
    }
    if (fits) answers.push_back(lamps);
  }
  std::sort(answers.begin(), answers.end());
  answers.erase(std::unique(answers.begin(), answers.end()), answers.end());
  if (answers.empty()) {
    std::printf("Impossible\n");
  } else {
    for (size_t index = 0; index < answers.size(); index++) {
      std::printf("%s\n", answers[index].c_str());
    }
  }
  return 0;
}

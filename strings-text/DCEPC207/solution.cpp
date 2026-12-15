#include <cctype>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  int leftover = std::getchar();
  while (leftover != '\n' && leftover != EOF) leftover = std::getchar();
  constexpr int symbolCount = 256;
  std::vector<std::string> names;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    names.clear();
    std::string currentName;
    int symbol;
    while ((symbol = std::getchar()) != '\n' && symbol != EOF) {
      if (std::isspace(static_cast<unsigned char>(symbol))) {
        if (!currentName.empty()) {
          names.push_back(currentName);
          currentName.clear();
        }
      } else {
        currentName.push_back(static_cast<char>(symbol));
      }
    }
    if (!currentName.empty()) names.push_back(currentName);
    int totalCounts[symbolCount] = {};
    for (const std::string &name : names) {
      for (char letter : name) totalCounts[static_cast<unsigned char>(letter)]++;
    }
    int largestTotal = 0;
    int globalLetter = 0;
    for (int index = 0; index < symbolCount; index++) {
      if (totalCounts[index] > largestTotal) {
        largestTotal = totalCounts[index];
        globalLetter = index;
      }
    }
    std::printf("Case #%d:\n", caseIndex);
    for (const std::string &name : names) {
      int nameCounts[symbolCount] = {};
      for (char letter : name) nameCounts[static_cast<unsigned char>(letter)]++;
      int largestName = 0;
      for (int value : nameCounts) {
        if (value > largestName) largestName = value;
      }
      int holders = 0;
      int nameLetter = 0;
      for (int index = 0; index < symbolCount; index++) {
        if (nameCounts[index] == largestName) {
          holders++;
          nameLetter = index;
        }
      }
      if (holders == 1 && nameLetter == globalLetter) {
        std::printf("%s\n", name.c_str());
      }
    }
  }
  return 0;
}

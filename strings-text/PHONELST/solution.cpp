#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int phoneCount;
    if (std::scanf("%d", &phoneCount) != 1) return 0;
    std::vector<std::string> phones(phoneCount);
    for (int index = 0; index < phoneCount; index++) {
      char buffer[16];
      if (std::scanf("%15s", buffer) != 1) return 0;
      phones[index] = buffer;
    }
    std::sort(phones.begin(), phones.end());
    bool consistent = true;
    for (int index = 1; index < phoneCount; index++) {
      if (phones[index].compare(0, phones[index - 1].size(),
                                phones[index - 1]) == 0) {
        consistent = false;
        break;
      }
    }
    std::printf("%s\n", consistent ? "YES" : "NO");
  }
  return 0;
}

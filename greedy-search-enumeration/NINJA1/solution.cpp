#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int length;
    if (std::scanf("%d", &length) != 1) return 0;
    std::vector<long long> speciesA(length);
    for (int index = 0; index < length; index++) {
      if (std::scanf("%lld", &speciesA[index]) != 1) return 0;
    }
    bool possible = true;
    long long highestChosen = -1;
    for (int index = 0; index < length; index++) {
      long long speciesB;
      if (std::scanf("%lld", &speciesB) != 1) return 0;
      if (!possible) continue;
      long long speciesAValue = speciesA[index];
      long long lower = speciesAValue < speciesB ? speciesAValue : speciesB;
      long long upper = speciesAValue < speciesB ? speciesB : speciesAValue;
      if (lower >= highestChosen) {
        highestChosen = lower;
      } else if (upper >= highestChosen) {
        highestChosen = upper;
      } else {
        possible = false;
      }
    }
    std::printf("%s\n", possible ? "YES" : "NO");
  }
  return 0;
}

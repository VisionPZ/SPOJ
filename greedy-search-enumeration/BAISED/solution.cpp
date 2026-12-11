#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int teamCount;
    if (std::scanf("%d", &teamCount) != 1) return 0;
    std::vector<int> preferences(teamCount);
    char name[64];
    for (int index = 0; index < teamCount; index++) {
      if (std::scanf("%63s %d", name, &preferences[index]) != 2) return 0;
    }
    std::sort(preferences.begin(), preferences.end());
    long long badness = 0;
    for (int index = 0; index < teamCount; index++) {
      const long long difference = static_cast<long long>(preferences[index]) - (index + 1);
      badness += difference < 0 ? -difference : difference;
    }
    std::printf("%lld\n", badness);
  }
  return 0;
}

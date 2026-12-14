#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int classCount;
  int studentCount;
  while (std::scanf("%d %d", &classCount, &studentCount) == 2) {
    std::vector<std::pair<int, int>> abilities;
    abilities.reserve(classCount * studentCount);
    for (int classIndex = 0; classIndex < classCount; classIndex++) {
      for (int studentIndex = 0; studentIndex < studentCount; studentIndex++) {
        int ability;
        if (std::scanf("%d", &ability) != 1) return 0;
        abilities.push_back(std::make_pair(ability, classIndex));
      }
    }
    std::sort(abilities.begin(), abilities.end());
    std::vector<int> counts(classCount, 0);
    int covered = 0;
    long long best = -1;
    int left = 0;
    for (int right = 0; right < classCount * studentCount; right++) {
      int rightClass = abilities[right].second;
      if (counts[rightClass] == 0) covered++;
      counts[rightClass]++;
      while (covered == classCount) {
        long long difference =
            static_cast<long long>(abilities[right].first) - abilities[left].first;
        if (best < 0 || difference < best) best = difference;
        int leftClass = abilities[left].second;
        counts[leftClass]--;
        if (counts[leftClass] == 0) covered--;
        left++;
      }
    }
    std::printf("%lld\n", best);
  }
  return 0;
}

#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int heroCount, towerCount, damage;
    if (std::scanf("%d %d %d", &heroCount, &towerCount, &damage) != 3) return 0;
    long long capacity = 0;
    for (int index = 0; index < heroCount; index++) {
      int health;
      if (std::scanf("%d", &health) != 1) return 0;
      capacity += (health - 1) / damage;
    }
    std::printf("%s\n", capacity >= towerCount ? "YES" : "NO");
  }
  return 0;
}

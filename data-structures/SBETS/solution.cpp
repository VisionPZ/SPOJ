#include <cstdio>
#include <string>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    std::string teams[16];
    int wins[16] = {0};
    int teamCount = 0;
    for (int match = 0; match < 16; match++) {
      char first[4];
      char second[4];
      int firstGoals = 0;
      int secondGoals = 0;
      if (std::scanf("%3s %3s %d %d", first, second, &firstGoals,
                     &secondGoals) != 4)
        return 0;
      std::string winner = firstGoals > secondGoals ? first : second;
      int slot = -1;
      for (int team = 0; team < teamCount; team++) {
        if (teams[team] == winner) {
          slot = team;
          break;
        }
      }
      if (slot < 0) {
        slot = teamCount++;
        teams[slot] = winner;
      }
      wins[slot]++;
    }
    for (int team = 0; team < teamCount; team++) {
      if (wins[team] == 4) std::printf("%s\n", teams[team].c_str());
    }
  }
  return 0;
}

#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int teamCount;
    int problemCount;
    if (std::scanf("%d %d", &teamCount, &problemCount) != 2) return 0;
    int solvedByTeam[10] = {};
    int solvedByProblem[10] = {};
    for (int team = 0; team < teamCount; team++) {
      for (int problem = 0; problem < problemCount; problem++) {
        int state;
        if (std::scanf("%d", &state) != 1) return 0;
        if (state == 1) {
          solvedByTeam[team]++;
          solvedByProblem[problem]++;
        }
      }
    }
    int everyProblemSolved = 1;
    for (int problem = 0; problem < problemCount; problem++) {
      if (solvedByProblem[problem] == 0) everyProblemSolved = 0;
    }
    int everyTeamSolvedOne = 1;
    int everyTeamBelowMax = 1;
    for (int team = 0; team < teamCount; team++) {
      if (solvedByTeam[team] < 1) everyTeamSolvedOne = 0;
      if (solvedByTeam[team] >= problemCount) everyTeamBelowMax = 0;
    }
    int score = 4 * everyProblemSolved + 2 * everyTeamSolvedOne + everyTeamBelowMax;
    std::printf("Case %d: %d\n", caseIndex, score);
  }
  return 0;
}

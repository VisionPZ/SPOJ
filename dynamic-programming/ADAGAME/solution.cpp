#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<int> numbers(caseCount);
  std::vector<int> moves(caseCount);
  int maxMoves = 0;
  for (int index = 0; index < caseCount; index++) {
    if (std::scanf("%d %d", &numbers[index], &moves[index]) != 2) return 0;
    if (moves[index] > maxMoves) maxMoves = moves[index];
  }
  const int LIMIT = 10000;
  std::vector<int> adaTurn(LIMIT);
  std::vector<int> vinitTurn(LIMIT);
  for (int number = 0; number < LIMIT; number++) {
    adaTurn[number] = number;
    vinitTurn[number] = number;
  }
  std::vector<std::vector<int>> waiting(maxMoves + 1);
  for (int index = 0; index < caseCount; index++) waiting[moves[index]].push_back(index);
  std::vector<bool> adaWins(caseCount, false);
  std::vector<int> nextAda(LIMIT);
  std::vector<int> nextVinit(LIMIT);
  for (int step = 1; step <= maxMoves; step++) {
    for (int number = 0; number < LIMIT; number++) {
      int highest = -1;
      int lowest = LIMIT;
      for (int place = 1; place <= 1000; place *= 10) {
        int digit = (number / place) % 10;
        int moved = number + (digit == 9 ? -9 : 1) * place;
        if (vinitTurn[moved] > highest) highest = vinitTurn[moved];
        if (adaTurn[moved] < lowest) lowest = adaTurn[moved];
      }
      nextAda[number] = highest;
      nextVinit[number] = lowest;
    }
    adaTurn.swap(nextAda);
    vinitTurn.swap(nextVinit);
    for (int index : waiting[step]) adaWins[index] = adaTurn[numbers[index]] > numbers[index];
  }
  for (int index = 0; index < caseCount; index++)
    std::printf("%s\n", adaWins[index] ? "Ada" : "Vinit");
  return 0;
}

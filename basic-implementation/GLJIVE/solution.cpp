#include <cstdio>
#include <cstdlib>

int main() {
  int total = 0;
  int answer = 0;
  for (int index = 0; index < 10; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    total += value;
    const int candidateDistance = std::abs(total - 100);
    const int answerDistance = std::abs(answer - 100);
    if (candidateDistance < answerDistance ||
        (candidateDistance == answerDistance && total > answer)) {
      answer = total;
    }
  }
  std::printf("%d\n", answer);
  return 0;
}

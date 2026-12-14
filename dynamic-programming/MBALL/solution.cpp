#include <cstdio>

int main() {
  const int maxScore = 100000;
  static long long ways[maxScore + 1];
  ways[0] = 1;
  const int plays[5] = {2, 3, 6, 7, 8};
  for (int playIndex = 0; playIndex < 5; playIndex++) {
    const int play = plays[playIndex];
    for (int score = play; score <= maxScore; score++) {
      ways[score] += ways[score - play];
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int score;
    if (std::scanf("%d", &score) != 1) return 0;
    std::printf("%lld\n", ways[score]);
  }
  return 0;
}

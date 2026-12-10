#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  while (true) {
    int firstCount;
    if (std::scanf("%d", &firstCount) != 1 || firstCount == 0) break;
    std::vector<int> first(firstCount);
    for (int index = 0; index < firstCount; index++) {
      if (std::scanf("%d", &first[index]) != 1) return 0;
    }
    int secondCount;
    if (std::scanf("%d", &secondCount) != 1 || secondCount == 0) break;
    std::vector<int> second(secondCount);
    for (int index = 0; index < secondCount; index++) {
      if (std::scanf("%d", &second[index]) != 1) return 0;
    }
    long long result = 0;
    long long sumFirst = 0;
    long long sumSecond = 0;
    int firstPosition = 0;
    int secondPosition = 0;
    while (firstPosition < firstCount && secondPosition < secondCount) {
      if (first[firstPosition] < second[secondPosition]) {
        sumFirst += first[firstPosition++];
      } else if (second[secondPosition] < first[firstPosition]) {
        sumSecond += second[secondPosition++];
      } else {
        result += std::max(sumFirst, sumSecond) + first[firstPosition];
        sumFirst = 0;
        sumSecond = 0;
        firstPosition++;
        secondPosition++;
      }
    }
    while (firstPosition < firstCount) sumFirst += first[firstPosition++];
    while (secondPosition < secondCount) sumSecond += second[secondPosition++];
    result += std::max(sumFirst, sumSecond);
    std::printf("%lld\n", result);
  }
  return 0;
}

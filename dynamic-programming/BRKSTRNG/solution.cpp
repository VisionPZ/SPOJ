#include <cstdio>
#include <vector>

int main() {
  int length;
  int cutCount;
  std::vector<int> position(1002);
  std::vector<long long> dp;
  std::vector<int> mid;
  while (std::scanf("%d %d", &length, &cutCount) == 2) {
    position[0] = 0;
    bool complete = true;
    for (int index = 1; index <= cutCount; index++) {
      if (std::scanf("%d", &position[index]) != 1) {
        complete = false;
        break;
      }
    }
    if (!complete) break;
    position[cutCount + 1] = length;
    int pieces = cutCount + 1;
    dp.assign((size_t)pieces * pieces, 0);
    mid.assign((size_t)pieces * pieces, 0);
    for (int index = 0; index < pieces; index++) {
      mid[(size_t)index * pieces + index] = index;
    }
    for (int span = 2; span <= pieces; span++) {
      for (int left = 0; left + span <= pieces; left++) {
        int right = left + span - 1;
        int low = mid[(size_t)left * pieces + right - 1];
        int high = mid[(size_t)(left + 1) * pieces + right];
        if (high > right - 1) high = right - 1;
        long long* row = dp.data() + (size_t)left * pieces;
        long long* leftPart = row + low;
        const long long* rightPart = dp.data() + (size_t)(low + 1) * pieces + right;
        long long bestValue = *leftPart + *rightPart;
        int bestSplit = low;
        for (int split = low + 1; split <= high; split++) {
          leftPart++;
          rightPart += pieces;
          long long value = *leftPart + *rightPart;
          if (value < bestValue) {
            bestValue = value;
            bestSplit = split;
          }
        }
        row[right] = bestValue + (position[right + 1] - position[left]);
        mid[(size_t)left * pieces + right] = bestSplit;
      }
    }
    std::printf("%lld\n", dp[pieces - 1]);
  }
  return 0;
}

#include <cstdio>

const int maxMonkeys = 100;

static long long producedBy(long long time, const long long* start,
                            const long long* step, int monkeyCount) {
  long long produced = 0;
  for (int index = 0; index < monkeyCount; index++) {
    if (time >= start[index]) {
      produced += (time - start[index]) / step[index] + 1;
    }
  }
  return produced;
}

static long long finishTime(long long coconutCount, const long long* start,
                            const long long* step, int monkeyCount,
                            long long cap) {
  if (coconutCount <= 0) {
    return 0;
  }
  long long low = 0;
  long long high = cap;
  while (low < high) {
    long long middle = low + (high - low) / 2;
    if (producedBy(middle, start, step, monkeyCount) >= coconutCount) {
      high = middle;
    } else {
      low = middle + 1;
    }
  }
  if (producedBy(low, start, step, monkeyCount) >= coconutCount) {
    return low;
  }
  return cap + 1;
}

int main() {
  long long totalTime;
  if (std::scanf("%lld", &totalTime) != 1) return 0;
  int firstCount;
  if (std::scanf("%d", &firstCount) != 1) return 0;
  long long firstStart[maxMonkeys];
  long long firstStep[maxMonkeys];
  for (int index = 0; index < firstCount; index++) {
    if (std::scanf("%lld %lld", &firstStart[index], &firstStep[index]) != 2) {
      return 0;
    }
  }
  int secondCount;
  if (std::scanf("%d", &secondCount) != 1) return 0;
  long long secondStart[maxMonkeys];
  long long secondStep[maxMonkeys];
  for (int index = 0; index < secondCount; index++) {
    if (std::scanf("%lld %lld", &secondStart[index], &secondStep[index]) != 2) {
      return 0;
    }
  }

  long long low = 0;
  long long high = maxMonkeys * totalTime + 1;
  while (low + 1 < high) {
    long long middle = low + (high - low) / 2;
    long long pickTime =
        finishTime(middle, firstStart, firstStep, firstCount, totalTime);
    long long openTime =
        finishTime(middle, secondStart, secondStep, secondCount, totalTime);
    if (pickTime + openTime <= totalTime) {
      low = middle;
    } else {
      high = middle;
    }
  }
  std::printf("%lld\n",
              finishTime(low, firstStart, firstStep, firstCount, totalTime));
  return 0;
}

#include <cstdio>
#include <vector>

static int balloonCount;
static std::vector<long long> points;

static long long countAtMost(long long limit) {
  long long subarrays = 0;
  long long windowSum = 0;
  int left = 0;
  for (int right = 0; right < balloonCount; right++) {
    windowSum += points[right];
    while (windowSum > limit) {
      windowSum -= points[left];
      left++;
    }
    subarrays += right - left + 1;
  }
  return subarrays;
}

int main() {
  while (true) {
    int balloons;
    long long rank;
    if (std::scanf("%d %lld", &balloons, &rank) != 2) break;
    balloonCount = balloons;
    points.assign(balloonCount, 0);
    long long total = 0;
    bool complete = true;
    for (int index = 0; index < balloonCount; index++) {
      if (std::scanf("%lld", &points[index]) != 1) {
        complete = false;
        break;
      }
      total += points[index];
    }
    if (!complete) break;
    long long low = 0;
    long long high = total;
    while (low < high) {
      long long middle = low + (high - low) / 2;
      if (countAtMost(middle) >= rank) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
    std::printf("%lld\n", low);
  }
  return 0;
}

#include <cstdio>
#include <vector>

int main() {
  int hotelCount;
  long long budget;
  if (std::scanf("%d %lld", &hotelCount, &budget) != 2) return 0;
  std::vector<int> values(hotelCount);
  for (int index = 0; index < hotelCount; index++) {
    if (std::scanf("%d", &values[index]) != 1) return 0;
  }
  long long sum = 0;
  long long best = 0;
  int left = 0;
  for (int right = 0; right < hotelCount; right++) {
    sum += values[right];
    while (sum > budget && left <= right) {
      sum -= values[left];
      left++;
    }
    if (sum > best) best = sum;
  }
  std::printf("%lld\n", best);
  return 0;
}

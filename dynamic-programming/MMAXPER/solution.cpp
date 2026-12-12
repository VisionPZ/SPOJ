#include <cstdio>
#include <cstdlib>

int main() {
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  long long endShort = 0;
  long long endLong = 0;
  int previousShortHeight = 0;
  int previousLongHeight = 0;
  for (int index = 0; index < count; index++) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    if (index == 0) {
      endShort = first;
      endLong = second;
      previousShortHeight = second;
      previousLongHeight = first;
      continue;
    }
    const long long shortFromShort = endShort + std::abs(second - previousShortHeight);
    const long long shortFromLong = endLong + std::abs(second - previousLongHeight);
    const long long longFromShort = endShort + std::abs(first - previousShortHeight);
    const long long longFromLong = endLong + std::abs(first - previousLongHeight);
    endShort = first + (shortFromShort > shortFromLong ? shortFromShort : shortFromLong);
    endLong = second + (longFromShort > longFromLong ? longFromShort : longFromLong);
    previousShortHeight = second;
    previousLongHeight = first;
  }
  std::printf("%lld\n", endShort > endLong ? endShort : endLong);
  return 0;
}

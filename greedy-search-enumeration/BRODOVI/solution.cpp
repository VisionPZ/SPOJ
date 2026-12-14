#include <cstdio>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<long long> periods;
  int ships = 0;
  for (int index = 0; index < n; index++) {
    long long day;
    if (std::scanf("%lld", &day) != 1) return 0;
    if (day == 1) continue;
    bool covered = false;
    for (long long period : periods) {
      if ((day - 1) % period == 0) {
        covered = true;
        break;
      }
    }
    if (!covered) {
      periods.push_back(day - 1);
      ships++;
    }
  }
  std::printf("%d\n", ships);
  return 0;
}

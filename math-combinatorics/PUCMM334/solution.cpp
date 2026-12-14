#include <cstdio>

int main() {
  int personCount;
  if (std::scanf("%d", &personCount) != 1) return 0;
  if (personCount < 0 || personCount > 100) return 0;
  int buckets[102] = {0};
  int outside = 0;
  for (int index = 0; index < personCount; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    if (value >= -1 && value <= personCount) {
      buckets[value + 1]++;
    } else {
      outside++;
    }
  }
  int answer = -1;
  int solutions = 0;
  if (outside == 0) {
    for (int white = 0; white <= personCount; white++) {
      if (buckets[white] == white && buckets[white + 1] == personCount - white) {
        answer = white;
        solutions++;
      }
    }
  }
  if (solutions != 1) answer = -1;
  std::printf("%d\n", answer);
  return 0;
}

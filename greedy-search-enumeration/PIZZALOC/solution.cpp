#include <cstdint>
#include <cstdio>

int main() {
  int restaurantCount = 0;
  int radius = 0;
  if (std::scanf("%d %d", &restaurantCount, &radius) != 2) return 0;
  int locationCount = 0;
  if (std::scanf("%d", &locationCount) != 1) return 0;
  int locationX[20] = {0};
  int locationY[20] = {0};
  for (int i = 0; i < locationCount; i++) {
    if (std::scanf("%d %d", &locationX[i], &locationY[i]) != 2) return 0;
  }
  int solitaireCount = 0;
  if (std::scanf("%d", &solitaireCount) != 1) return 0;
  int solitaireX[100] = {0};
  int solitaireY[100] = {0};
  int solitairePeople[100] = {0};
  for (int i = 0; i < solitaireCount; i++) {
    if (std::scanf("%d %d %d", &solitaireX[i], &solitaireY[i],
                   &solitairePeople[i]) != 3) {
      return 0;
    }
  }
  const long long radiusSquared = 1LL * radius * radius;
  uint64_t coverLow[20] = {0};
  uint64_t coverHigh[20] = {0};
  for (int i = 0; i < locationCount; i++) {
    for (int j = 0; j < solitaireCount; j++) {
      const long long dx = locationX[i] - solitaireX[j];
      const long long dy = locationY[i] - solitaireY[j];
      if (dx * dx + dy * dy <= radiusSquared) {
        if (j < 64) {
          coverLow[i] |= 1ULL << j;
        } else {
          coverHigh[i] |= 1ULL << (j - 64);
        }
      }
    }
  }
  auto coveredPeople = [&](uint64_t low, uint64_t high) {
    long long total = 0;
    while (low != 0) {
      const int index = __builtin_ctzll(low);
      low &= low - 1;
      total += solitairePeople[index];
    }
    while (high != 0) {
      const int index = __builtin_ctzll(high) + 64;
      high &= high - 1;
      total += solitairePeople[index];
    }
    return total;
  };
  long long best = 0;
  const unsigned int limit = 1u << locationCount;
  unsigned int combination = (1u << restaurantCount) - 1u;
  while (combination < limit) {
    uint64_t low = 0;
    uint64_t high = 0;
    unsigned int bits = combination;
    while (bits != 0) {
      const int index = __builtin_ctz(bits);
      bits &= bits - 1;
      low |= coverLow[index];
      high |= coverHigh[index];
    }
    const long long people = coveredPeople(low, high);
    if (people > best) best = people;
    const unsigned int lowest = combination & (~combination + 1u);
    const unsigned int next = combination + lowest;
    combination = (((next ^ combination) >> 2) / lowest) | next;
  }
  std::printf("%lld\n", best);
  return 0;
}

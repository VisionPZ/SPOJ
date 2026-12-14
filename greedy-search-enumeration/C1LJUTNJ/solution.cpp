#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  long long candies;
  int children;
  if (std::scanf("%lld %d", &candies, &children) != 2) return 0;
  std::vector<long long> wishes(static_cast<size_t>(children));
  long long total = 0;
  for (int index = 0; index < children; index++) {
    if (std::scanf("%lld", &wishes[static_cast<size_t>(index)]) != 1) return 0;
    total += wishes[static_cast<size_t>(index)];
  }
  std::sort(wishes.begin(), wishes.end());
  unsigned long long deficit = static_cast<unsigned long long>(total - candies);
  unsigned long long anger = 0;
  for (int index = 0; index < children; index++) {
    unsigned long long left = static_cast<unsigned long long>(children - index);
    unsigned long long cap = static_cast<unsigned long long>(wishes[static_cast<size_t>(index)]);
    if (cap * left <= deficit) {
      anger += cap * cap;
      deficit -= cap;
    } else {
      unsigned long long level = deficit / left;
      unsigned long long extra = deficit % left;
      anger += extra * (level + 1) * (level + 1) + (left - extra) * level * level;
      break;
    }
  }
  std::printf("%llu\n", anger);
  return 0;
}

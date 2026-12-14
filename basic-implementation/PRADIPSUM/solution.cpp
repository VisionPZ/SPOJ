#include <cstdio>

int main() {
  long long first;
  while (std::scanf("%lld", &first) == 1) {
    long long second;
    if (std::scanf("%lld", &second) != 1) return 0;
    if (first > second) {
      long long temporary = first;
      first = second;
      second = temporary;
    }
    long long count = second - first + 1;
    std::printf("%lld\n", (first + second) * count / 2);
  }
  return 0;
}

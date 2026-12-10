#include <cstdio>
#include <unordered_set>

int main() {
  long long value;
  while (std::scanf("%lld", &value) == 1) {
    std::unordered_set<long long> seen;
    long long steps = 0;
    while (value != 1 && !seen.count(value)) {
      seen.insert(value);
      long long next = 0;
      while (value) {
        const long long digit = value % 10;
        next += digit * digit;
        value /= 10;
      }
      value = next;
      steps++;
    }
    std::printf("%lld\n", value == 1 ? steps : -1);
  }
  return 0;
}

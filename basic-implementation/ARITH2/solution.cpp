#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
    char op[2];
    while (std::scanf("%1s", op) == 1 && op[0] != '=') {
      long long next;
      if (std::scanf("%lld", &next) != 1) return 0;
      if (op[0] == '+') value += next;
      else if (op[0] == '-') value -= next;
      else if (op[0] == '*') value *= next;
      else value /= next;
    }
    std::printf("%lld\n", value);
  }
  return 0;
}

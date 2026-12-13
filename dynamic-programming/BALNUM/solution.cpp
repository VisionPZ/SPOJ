#include <cstdio>

static const int STATES = 59049;
static const int MAX_DIGITS = 20;

static int power3[10];
static int transition[STATES][10];
static unsigned long long ways[MAX_DIGITS + 1][STATES];

static int advance(int mask, int digit) {
  int place = power3[digit];
  int state = (mask / place) % 3;
  int next = state == 1 ? 2 : 1;
  return mask + (next - state) * place;
}

static bool balanced(int mask) {
  if (mask == 0) return false;
  for (int digit = 0; digit < 10; digit++) {
    int state = (mask / power3[digit]) % 3;
    if (state == 0) continue;
    if (digit % 2 == 0) {
      if (state != 1) return false;
    } else if (state != 2) {
      return false;
    }
  }
  return true;
}

static unsigned long long countUpTo(unsigned long long limit) {
  char digits[MAX_DIGITS + 4];
  int length = std::snprintf(digits, sizeof(digits), "%llu", limit);
  unsigned long long total = 0;
  int mask = 0;
  for (int position = 0; position < length; position++) {
    int current = digits[position] - '0';
    int remaining = length - position - 1;
    for (int digit = 0; digit < current; digit++) {
      int next = (mask == 0 && digit == 0) ? 0 : transition[mask][digit];
      total += ways[remaining][next];
    }
    if (mask != 0 || current != 0) mask = transition[mask][current];
  }
  if (balanced(mask)) total++;
  return total;
}

int main() {
  power3[0] = 1;
  for (int digit = 1; digit < 10; digit++) power3[digit] = power3[digit - 1] * 3;
  for (int mask = 0; mask < STATES; mask++)
    for (int digit = 0; digit < 10; digit++) transition[mask][digit] = advance(mask, digit);
  for (int mask = 1; mask < STATES; mask++) ways[0][mask] = balanced(mask) ? 1 : 0;
  for (int length = 1; length <= MAX_DIGITS; length++)
    for (int mask = 0; mask < STATES; mask++) {
      unsigned long long total = 0;
      if (mask == 0) {
        total += ways[length - 1][0];
        for (int digit = 1; digit < 10; digit++) total += ways[length - 1][transition[0][digit]];
      } else {
        for (int digit = 0; digit < 10; digit++) total += ways[length - 1][transition[mask][digit]];
      }
      ways[length][mask] = total;
    }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    unsigned long long low;
    unsigned long long high;
    if (std::scanf("%llu %llu", &low, &high) != 2) return 0;
    std::printf("%llu\n", countUpTo(high) - countUpTo(low - 1));
  }
  return 0;
}

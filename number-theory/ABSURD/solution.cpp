#include <cstdio>

static int absurdity(long long value) {
  while (value % 10 == 0) {
    value /= 10;
  }
  int digits = 0;
  for (long long rest = value; rest > 0; rest /= 10) {
    digits++;
  }
  return 2 * digits - (value % 10 == 5 ? 1 : 0);
}

static int blockMinimum(long long low, long long high) {
  int digits = 0;
  for (long long rest = low; rest > 0; rest /= 10) {
    digits++;
  }
  long long blockEnd = 1;
  for (int index = 0; index < digits; index++) {
    blockEnd *= 10;
  }
  blockEnd -= 1;
  long long last = high < blockEnd ? high : blockEnd;
  long long endingInFive = low - low % 10 + 5;
  if (endingInFive < low) {
    endingInFive += 10;
  }
  return 2 * digits - (endingInFive <= last ? 1 : 0);
}

static int minimalAbsurdity(long long low, long long high) {
  int best = 1000;
  for (long long scale = 1; scale <= high; scale *= 10) {
    long long left = (low + scale - 1) / scale;
    long long right = high / scale;
    if (left <= right) {
      int value = blockMinimum(left, right);
      if (value < best) {
        best = value;
      }
    }
  }
  return best;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  while (caseCount-- > 0) {
    long long price;
    if (std::scanf("%lld", &price) != 1) {
      return 0;
    }
    long long low = (19 * price + 19) / 20;
    long long high = 21 * price / 20;
    int best = minimalAbsurdity(low, high);
    std::printf("%s\n", best < absurdity(price) ? "absurd" : "not absurd");
  }
  return 0;
}

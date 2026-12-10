#include <cstdint>
#include <cstdio>

static int64_t power10[19];

static int64_t digitSumAt(int64_t limit, int length, int position) {
  if (limit < 0) return 0;
  const int64_t place = power10[length - position - 1];
  const int64_t higher = limit / (place * 10);
  const int64_t current = (limit / place) % 10;
  const int64_t lower = limit % place;
  int64_t total = higher * 45 * place;
  total += current * (current - 1) / 2 * place;
  total += current * (lower + 1);
  return total;
}

static int64_t alternatingSum(int64_t low, int64_t high, int length) {
  int64_t total = 0;
  for (int position = 0; position < length; position++) {
    const int64_t count = digitSumAt(high, length, position)
                          - digitSumAt(low - 1, length, position);
    if (position % 2 == 0) total += count;
    else total -= count;
  }
  return total;
}

static int64_t parityWeightedSum(int64_t low, int64_t high, int length) {
  const int64_t lastSign = (length % 2 == 1) ? 1 : -1;
  int64_t total = 0;
  for (int lastDigit = 0; lastDigit <= 9; lastDigit++) {
    int64_t highPrefix = high / 10;
    if (lastDigit > high % 10) highPrefix -= 1;
    int64_t lowPrefix = (low - lastDigit + 9) / 10;
    if (lowPrefix < 0) lowPrefix = 0;
    if (lowPrefix > highPrefix) continue;
    int64_t prefixAlt = 0;
    for (int position = 0; position < length - 1; position++) {
      const int64_t count = digitSumAt(highPrefix, length - 1, position)
                            - digitSumAt(lowPrefix - 1, length - 1, position);
      if (position % 2 == 0) prefixAlt += count;
      else prefixAlt -= count;
    }
    const int64_t count = highPrefix - lowPrefix + 1;
    int64_t contribution = prefixAlt + lastSign * int64_t(lastDigit) * count;
    if (lastDigit % 2 == 0) total += contribution;
    else total -= contribution;
  }
  return total;
}

static int64_t solve(int64_t value) {
  int64_t total = 0;
  int64_t digitsBefore = 0;
  for (int length = 1; length <= 16; length++) {
    const int64_t low = power10[length - 1];
    if (value < low) break;
    int64_t high = power10[length] - 1;
    if (high > value) high = value;
    const int64_t parity = digitsBefore % 2;
    int64_t contribution;
    if (length % 2 == 0) {
      contribution = alternatingSum(low, high, length);
    } else {
      contribution = parityWeightedSum(low, high, length);
      if (low % 2 == 1) contribution = -contribution;
    }
    if (parity == 0) total += contribution;
    else total -= contribution;
    digitsBefore += 9 * low * length;
  }
  return total;
}

int main() {
  power10[0] = 1;
  for (int index = 1; index <= 18; index++) power10[index] = power10[index - 1] * 10;
  long long value;
  while (std::scanf("%lld", &value) == 1 && value != 0) {
    std::printf("%lld\n", static_cast<long long>(solve(value)));
  }
  return 0;
}

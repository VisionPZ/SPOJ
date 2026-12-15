#include <cstdio>

namespace {

int length;
int chosen[8];
int tally[10];
long long digitPower[10];
long long lowerBound;
long long upperBound;

bool sameDigits(long long value) {
  int seen[10] = {0};
  for (int index = 0; index < length; ++index) {
    ++seen[value % 10];
    value /= 10;
  }
  if (value != 0) {
    return false;
  }
  for (int digit = 0; digit < 10; ++digit) {
    if (seen[digit] != tally[digit]) {
      return false;
    }
  }
  return true;
}

int enumerateMultisets(int position, int maximum, long long sum) {
  if (position == length) {
    if (sum < lowerBound || sum >= upperBound) {
      return 0;
    }
    return sameDigits(sum) ? 1 : 0;
  }
  int total = 0;
  for (int digit = maximum; digit >= 0; --digit) {
    chosen[position] = digit;
    ++tally[digit];
    total += enumerateMultisets(position + 1, digit, sum + digitPower[digit]);
    --tally[digit];
  }
  return total;
}

int solve(int digitsCount) {
  length = digitsCount;
  for (int digit = 0; digit < 10; ++digit) {
    tally[digit] = 0;
    digitPower[digit] = 1;
    for (int step = 0; step < length; ++step) {
      digitPower[digit] *= digit;
    }
  }
  lowerBound = 1;
  for (int step = 1; step < length; ++step) {
    lowerBound *= 10;
  }
  upperBound = lowerBound * 10;
  return enumerateMultisets(0, 9, 0);
}

}

int main() {
  int digitsCount;
  while (std::scanf("%d", &digitsCount) == 1) {
    if (digitsCount < 1 || digitsCount > 8) {
      continue;
    }
    std::printf("%d\n", solve(digitsCount));
  }
  return 0;
}

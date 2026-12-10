#include <cstdio>

namespace {

const int maxCandidates = 256;

struct IntegerPair {
  long long first;
  long long second;
  char secondText[16];
};

IntegerPair pairs[maxCandidates];
int pairCount;
long long powerOfTen[12];

int digitCount(long long value) {
  int count = 1;
  while (value >= 10) {
    value /= 10;
    ++count;
  }
  return count;
}

void addPair(long long first, long long second, int secondDigits) {
  for (int index = 0; index < pairCount; ++index) {
    if (pairs[index].first == first) return;
  }
  IntegerPair& entry = pairs[pairCount];
  entry.first = first;
  entry.second = second;
  char reversed[16];
  int length = 0;
  long long value = second;
  do {
    reversed[length++] = (char)('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (length < secondDigits) reversed[length++] = '0';
  for (int index = 0; index < length; ++index) {
    entry.secondText[index] = reversed[length - 1 - index];
  }
  entry.secondText[length] = '\0';
  ++pairCount;
}

void consider(long long prefix, int removedDigit, int suffixDigits, long long suffix,
              long long target) {
  long long first = prefix * powerOfTen[suffixDigits + 1]
                  + (long long)removedDigit * powerOfTen[suffixDigits] + suffix;
  long long second = prefix * powerOfTen[suffixDigits] + suffix;
  if (first < 10 || first + second != target) return;
  if (prefix == 0 && removedDigit == 0) return;
  addPair(first, second, digitCount(first) - 1);
}

void solveCase(long long target) {
  pairCount = 0;
  for (int suffixDigits = 0; suffixDigits <= 9; ++suffixDigits) {
    long long base = powerOfTen[suffixDigits];
    long long quotient = target / base;
    long long remainder = target % base;
    for (int removedDigit = 0; removedDigit <= 9; ++removedDigit) {
      if (remainder % 2 == 0) {
        long long prefixEleven = quotient - removedDigit;
        if (prefixEleven >= 0 && prefixEleven % 11 == 0) {
          consider(prefixEleven / 11, removedDigit, suffixDigits, remainder / 2, target);
        }
      }
      if (quotient >= 1) {
        long long doubledSuffix = remainder + base;
        if (doubledSuffix % 2 == 0) {
          long long prefixEleven = quotient - 1 - removedDigit;
          if (prefixEleven >= 0 && prefixEleven % 11 == 0) {
            consider(prefixEleven / 11, removedDigit, suffixDigits, doubledSuffix / 2, target);
          }
        }
      }
    }
  }
  for (int index = 1; index < pairCount; ++index) {
    IntegerPair key = pairs[index];
    int position = index - 1;
    while (position >= 0 && pairs[position].first > key.first) {
      pairs[position + 1] = pairs[position];
      --position;
    }
    pairs[position + 1] = key;
  }
  printf("%d\n", pairCount);
  for (int index = 0; index < pairCount; ++index) {
    printf("%lld + %s = %lld\n", pairs[index].first, pairs[index].secondText, target);
  }
}

}

int main() {
  powerOfTen[0] = 1;
  for (int index = 1; index < 12; ++index) powerOfTen[index] = powerOfTen[index - 1] * 10;
  int testCount = 0;
  if (scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    long long target = 0;
    if (scanf("%lld", &target) != 1) return 0;
    solveCase(target);
  }
  return 0;
}

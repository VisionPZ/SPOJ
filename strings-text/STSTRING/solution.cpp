#include <cstdio>
#include <cstring>

namespace {

const int ALPHABET = 10;
const int MAX_LENGTH = 6;

long long suffixWays[MAX_LENGTH + 1][ALPHABET];

bool adjacent(int first, int second) {
  int difference = first - second;
  if (difference < 0) difference = -difference;
  return difference > 1;
}

bool validString(const char* text, int length) {
  for (int index = 0; index < length; index++) {
    if (text[index] < 'A' || text[index] >= 'A' + ALPHABET) return false;
  }
  for (int index = 1; index < length; index++) {
    if (!adjacent(text[index - 1] - 'A', text[index] - 'A')) return false;
  }
  return true;
}

long long countLess(const char* bound, int length) {
  long long result = 0;
  int previous = -1;
  for (int position = 0; position < length; position++) {
    int limit = bound[position] - 'A';
    if (limit < 0) limit = 0;
    if (limit > ALPHABET) limit = ALPHABET;
    for (int digit = 0; digit < limit; digit++) {
      if (previous >= 0 && !adjacent(previous, digit)) continue;
      result += suffixWays[length - position - 1][digit];
    }
    int current = bound[position] - 'A';
    if (current < 0 || current >= ALPHABET) break;
    if (previous >= 0 && !adjacent(previous, current)) break;
    previous = current;
  }
  return result;
}

long long totalStrings(int length) {
  long long result = 0;
  for (int digit = 0; digit < ALPHABET; digit++) result += suffixWays[length - 1][digit];
  return result;
}

}

int main() {
  for (int digit = 0; digit < ALPHABET; digit++) suffixWays[0][digit] = 1;
  for (int length = 1; length <= MAX_LENGTH; length++) {
    for (int previous = 0; previous < ALPHABET; previous++) {
      long long result = 0;
      for (int digit = 0; digit < ALPHABET; digit++) {
        if (adjacent(previous, digit)) result += suffixWays[length - 1][digit];
      }
      suffixWays[length][previous] = result;
    }
  }
  char first[MAX_LENGTH + 2];
  char second[MAX_LENGTH + 2];
  while (std::scanf("%6s %6s", first, second) == 2) {
    int firstLength = static_cast<int>(std::strlen(first));
    int secondLength = static_cast<int>(std::strlen(second));
    long long answer = 0;
    for (int length = firstLength; length <= secondLength; length++) {
      bool lowerBound = length == firstLength;
      bool upperBound = length == secondLength;
      if (lowerBound && upperBound) {
        long long range = countLess(second, length) - countLess(first, length) -
                          (validString(first, length) ? 1 : 0);
        if (range > 0) answer += range;
      } else if (lowerBound) {
        answer += totalStrings(length) - countLess(first, length) -
                  (validString(first, length) ? 1 : 0);
      } else if (upperBound) {
        answer += countLess(second, length);
      } else {
        answer += totalStrings(length);
      }
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}

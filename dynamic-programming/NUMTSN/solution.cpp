#include <cstdio>
#include <cstring>
#include <string>

namespace {

constexpr int MOD = 1000000007;
constexpr int MAX_LEN = 51;
constexpr int OFFSET = MAX_LEN + 1;
constexpr int SPAN = 2 * MAX_LEN + 3;

int ways[MAX_LEN + 1][SPAN][SPAN][2];

void buildWays() {
  ways[0][OFFSET][OFFSET][1] = 1;
  for (int remaining = 1; remaining <= MAX_LEN; ++remaining) {
    for (int first = -MAX_LEN; first <= MAX_LEN; ++first) {
      for (int second = -MAX_LEN; second <= MAX_LEN; ++second) {
        for (int seen = 0; seen < 2; ++seen) {
          long long total = 7LL * ways[remaining - 1][first + OFFSET][second + OFFSET][seen];
          total += ways[remaining - 1][first + 1 + OFFSET][second + OFFSET][1];
          total += ways[remaining - 1][first - 1 + OFFSET][second + 1 + OFFSET][seen];
          total += ways[remaining - 1][first + OFFSET][second - 1 + OFFSET][seen];
          ways[remaining][first + OFFSET][second + OFFSET][seen] = static_cast<int>(total % MOD);
        }
      }
    }
  }
}

int countUpto(const char* text) {
  int length = static_cast<int>(std::strlen(text));
  int first = 0;
  int second = 0;
  int seen = 0;
  long long total = 0;
  for (int position = 0; position < length; ++position) {
    int digit = text[position] - '0';
    int remaining = length - position - 1;
    for (int smaller = 0; smaller < digit; ++smaller) {
      int nextFirst = first;
      int nextSecond = second;
      int nextSeen = seen;
      if (smaller == 3) {
        ++nextFirst;
        nextSeen = 1;
      } else if (smaller == 6) {
        --nextFirst;
        ++nextSecond;
      } else if (smaller == 9) {
        --nextSecond;
      }
      total += ways[remaining][nextFirst + OFFSET][nextSecond + OFFSET][nextSeen];
    }
    if (digit == 3) {
      ++first;
      seen = 1;
    } else if (digit == 6) {
      --first;
      ++second;
    } else if (digit == 9) {
      --second;
    }
  }
  if (first == 0 && second == 0 && seen == 1) {
    ++total;
  }
  return static_cast<int>(total % MOD);
}

std::string decrement(std::string value) {
  if (value.find_first_not_of('0') == std::string::npos) {
    return "0";
  }
  int position = static_cast<int>(value.size()) - 1;
  while (position >= 0 && value[position] == '0') {
    value[position] = '9';
    --position;
  }
  if (position >= 0) {
    --value[position];
  }
  std::size_t start = value.find_first_not_of('0');
  if (start == std::string::npos) {
    return "0";
  }
  return value.substr(start);
}

}

int main() {
  buildWays();
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  for (int index = 0; index < caseCount; ++index) {
    char lower[128];
    char upper[128];
    if (std::scanf("%127s", lower) != 1) {
      return 0;
    }
    if (std::scanf("%127s", upper) != 1) {
      return 0;
    }
    std::string below = decrement(std::string(lower));
    long long answer = countUpto(upper) - countUpto(below.c_str());
    answer %= MOD;
    if (answer < 0) {
      answer += MOD;
    }
    std::printf("%d\n", static_cast<int>(answer));
  }
  return 0;
}

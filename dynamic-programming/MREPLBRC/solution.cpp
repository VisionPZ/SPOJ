#include <cstdio>
#include <cstring>

namespace {

const int kMod = 100000;
const int kCap = 100000;
const int kMaxLength = 205;

int pairWays(char left, char right) {
  if (left == '?' && right == '?') return 3;
  if (left == '?') {
    if (right == ')' || right == ']' || right == '}') return 1;
    return 0;
  }
  if (right == '?') {
    if (left == '(' || left == '[' || left == '{') return 1;
    return 0;
  }
  if ((left == '(' && right == ')') || (left == '[' && right == ']') ||
      (left == '{' && right == '}')) {
    return 1;
  }
  return 0;
}

}

int main() {
  int declaredLength;
  while (std::scanf("%d", &declaredLength) == 1) {
    char text[kMaxLength];
    if (std::scanf("%204s", text) != 1) break;
    int length = static_cast<int>(std::strlen(text));
    static long long waysMod[kMaxLength][kMaxLength];
    static long long waysCap[kMaxLength][kMaxLength];
    for (int start = 0; start < length; start++) {
      for (int end = 0; end < length; end++) {
        waysMod[start][end] = 0;
        waysCap[start][end] = 0;
      }
    }
    for (int span = 2; span <= length; span += 2) {
      for (int start = 0; start + span <= length; start++) {
        int end = start + span - 1;
        long long totalMod = 0;
        long long totalCap = 0;
        for (int match = start + 1; match <= end; match += 2) {
          int ways = pairWays(text[start], text[match]);
          if (ways == 0) continue;
          long long leftMod = start + 1 <= match - 1 ? waysMod[start + 1][match - 1] : 1;
          long long rightMod = match + 1 <= end ? waysMod[match + 1][end] : 1;
          totalMod = (totalMod + ways * leftMod % kMod * rightMod) % kMod;
          long long leftCap = start + 1 <= match - 1 ? waysCap[start + 1][match - 1] : 1;
          long long rightCap = match + 1 <= end ? waysCap[match + 1][end] : 1;
          long long termCap = ways * leftCap * rightCap;
          if (termCap > kCap) termCap = kCap;
          totalCap += termCap;
          if (totalCap > kCap) totalCap = kCap;
        }
        waysMod[start][end] = totalMod;
        waysCap[start][end] = totalCap;
      }
    }
    long long answer = waysMod[0][length - 1];
    if (waysCap[0][length - 1] >= kCap) {
      std::printf("%05lld\n", answer);
    } else {
      std::printf("%lld\n", answer);
    }
  }
  return 0;
}

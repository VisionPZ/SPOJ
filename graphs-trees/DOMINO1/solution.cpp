#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>

int main() {
  int tileCount;
  if (std::scanf("%d", &tileCount) != 1) return 0;
  long long whiteLoops = 0;
  long long blackLoops = 0;
  std::vector<int> whiteToBlack;
  std::vector<int> blackToWhite;
  char tile[128];
  for (int index = 0; index < tileCount; index++) {
    if (std::scanf("%127s", tile) != 1) return 0;
    int length = static_cast<int>(std::strlen(tile));
    char first = tile[0];
    char last = tile[length - 1];
    if (first == last) {
      if (first == 'B') {
        whiteLoops += length;
      } else {
        blackLoops += length;
      }
    } else if (first == 'B') {
      whiteToBlack.push_back(length);
    } else {
      blackToWhite.push_back(length);
    }
  }
  std::sort(whiteToBlack.begin(), whiteToBlack.end(),
            [](int left, int right) { return left > right; });
  std::sort(blackToWhite.begin(), blackToWhite.end(),
            [](int left, int right) { return left > right; });
  long long answer;
  if (whiteToBlack.empty() && blackToWhite.empty()) {
    answer = std::max(whiteLoops, blackLoops);
  } else {
    int useWhiteToBlack = std::min(static_cast<int>(whiteToBlack.size()),
                                   static_cast<int>(blackToWhite.size()) + 1);
    int useBlackToWhite = std::min(static_cast<int>(blackToWhite.size()),
                                   static_cast<int>(whiteToBlack.size()) + 1);
    answer = whiteLoops + blackLoops;
    for (int index = 0; index < useWhiteToBlack; index++) {
      answer += whiteToBlack[index];
    }
    for (int index = 0; index < useBlackToWhite; index++) {
      answer += blackToWhite[index];
    }
  }
  std::printf("%lld\n", answer);
  return 0;
}

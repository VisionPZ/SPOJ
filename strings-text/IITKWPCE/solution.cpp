#include <algorithm>
#include <cstdio>
#include <cstring>

namespace {

constexpr int kMaxLength = 2000;
constexpr int kMaxNodes = kMaxLength + 3;
constexpr int kAlphabet = 26;

char text[kMaxLength + 5];
int length[kMaxNodes];
int suffixLink[kMaxNodes];
int transition[kMaxNodes][kAlphabet];
int delta[kMaxNodes];
int seriesLink[kMaxNodes];
int seriesBest[kMaxNodes];
int best[kMaxLength + 1];

int solve(int n) {
  length[0] = -1;
  suffixLink[0] = 0;
  length[1] = 0;
  suffixLink[1] = 0;
  std::memset(transition, 0, sizeof(transition));
  int nodes = 2;
  int last = 1;
  best[0] = 0;
  for (int i = 0; i < n; i++) {
    const int letter = text[i] - 'a';
    int current = last;
    while (true) {
      const int span = length[current];
      if (i - span - 1 >= 0 && text[i - span - 1] == text[i]) break;
      current = suffixLink[current];
    }
    if (transition[current][letter] != 0) {
      last = transition[current][letter];
    } else {
      const int created = nodes++;
      length[created] = length[current] + 2;
      transition[current][letter] = created;
      if (length[created] == 1) {
        suffixLink[created] = 1;
      } else {
        int candidate = suffixLink[current];
        while (true) {
          const int span = length[candidate];
          if (i - span - 1 >= 0 && text[i - span - 1] == text[i]) break;
          candidate = suffixLink[candidate];
        }
        suffixLink[created] = transition[candidate][letter];
      }
      delta[created] = length[created] - length[suffixLink[created]];
      seriesLink[created] =
          delta[created] == delta[suffixLink[created]]
              ? seriesLink[suffixLink[created]]
              : suffixLink[created];
      last = created;
    }
    best[i + 1] = i + 1;
    for (int node = last; length[node] > 0; node = seriesLink[node]) {
      seriesBest[node] =
          best[i + 1 - (length[seriesLink[node]] + delta[node])];
      if (delta[node] == delta[suffixLink[node]]) {
        seriesBest[node] =
            std::min(seriesBest[node], seriesBest[suffixLink[node]]);
      }
      best[i + 1] = std::min(best[i + 1], seriesBest[node] + 1);
    }
  }
  return best[n];
}

}

int main() {
  int cases;
  if (std::scanf("%d", &cases) != 1) return 0;
  while (cases-- > 0) {
    if (std::scanf("%2004s", text) != 1) break;
    std::printf("%d\n", solve(static_cast<int>(std::strlen(text))));
  }
  return 0;
}

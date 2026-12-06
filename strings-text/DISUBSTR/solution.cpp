#include <cstdio>
#include <cstring>

const int maxStringLength = 1005;

struct SuffixAutomaton {
  int length[2 * maxStringLength];
  int link[2 * maxStringLength];
  int next[2 * maxStringLength][26];
  int stateCount;
  int last;
  void init() {
    stateCount = 1;
    last = 0;
    length[0] = 0;
    link[0] = -1;
    for (int c = 0; c < 26; ++c) next[0][c] = 0;
  }
  void extend(int ch) {
    int current = stateCount++;
    length[current] = length[last] + 1;
    for (int c = 0; c < 26; ++c) next[current][c] = 0;
    int p = last;
    while (p != -1 && !next[p][ch]) {
      next[p][ch] = current;
      p = link[p];
    }
    if (p == -1) {
      link[current] = 0;
    } else {
      int q = next[p][ch];
      if (length[p] + 1 == length[q]) {
        link[current] = q;
      } else {
        int clone = stateCount++;
        length[clone] = length[p] + 1;
        for (int c = 0; c < 26; ++c) next[clone][c] = next[q][c];
        link[clone] = link[q];
        while (p != -1 && next[p][ch] == q) {
          next[p][ch] = clone;
          p = link[p];
        }
        link[q] = link[current] = clone;
      }
    }
    last = current;
  }
  long long distinctCount() {
    long long total = 0;
    for (int i = 1; i < stateCount; ++i) {
      total += length[i] - length[link[i]];
    }
    return total;
  }
};

SuffixAutomaton automaton;
char inputBuffer[2000005];

int main() {
  int caseCount;
  if (scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    scanf("%s", inputBuffer);
    automaton.init();
    for (int i = 0; inputBuffer[i] != '\0'; ++i) {
      automaton.extend(inputBuffer[i] - 'A');
    }
    printf("%lld\n", automaton.distinctCount());
  }
  return 0;
}
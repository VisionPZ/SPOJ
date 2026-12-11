#include <algorithm>
#include <cstdio>
#include <cstring>
#include <vector>

static const int maxStates = 180005;
static int transitions[maxStates][26];
static int link[maxStates];
static int longest[maxStates];
static long long ways[maxStates];
static int stateCount;
static int lastState;
static int order[maxStates];
static int bucket[maxStates];

int main() {
  static char text[90005];
  if (std::scanf("%90000s", text) != 1) return 0;
  const int length = static_cast<int>(std::strlen(text));
  link[0] = -1;
  lastState = 0;
  for (int position = 0; position < length; position++) {
    const int character = text[position] - 'a';
    const int current = ++stateCount;
    longest[current] = longest[lastState] + 1;
    int cursor = lastState;
    while (cursor != -1 && transitions[cursor][character] == 0) {
      transitions[cursor][character] = current;
      cursor = link[cursor];
    }
    if (cursor == -1) {
      link[current] = 0;
    } else {
      const int target = transitions[cursor][character];
      if (longest[cursor] + 1 == longest[target]) {
        link[current] = target;
      } else {
        const int clone = ++stateCount;
        longest[clone] = longest[cursor] + 1;
        std::memcpy(transitions[clone], transitions[target], sizeof(transitions[target]));
        link[clone] = link[target];
        while (cursor != -1 && transitions[cursor][character] == target) {
          transitions[cursor][character] = clone;
          cursor = link[cursor];
        }
        link[target] = clone;
        link[current] = clone;
      }
    }
    lastState = current;
  }
  const int total = stateCount + 1;
  for (int state = 0; state < total; state++) bucket[longest[state] + 1]++;
  for (int value = 1; value <= length; value++) bucket[value] += bucket[value - 1];
  for (int state = 0; state < total; state++) order[--bucket[longest[state] + 1]] = state;
  for (int index = total - 1; index >= 0; index--) {
    const int state = order[index];
    long long totalWays = 0;
    for (int character = 0; character < 26; character++) {
      if (transitions[state][character]) totalWays += 1 + ways[transitions[state][character]];
    }
    ways[state] = totalWays;
  }
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  while (queryCount--) {
    long long rank;
    if (std::scanf("%lld", &rank) != 1) return 0;
    int state = 0;
    while (true) {
      bool advanced = false;
      for (int character = 0; character < 26 && !advanced; character++) {
        const int target = transitions[state][character];
        if (!target) continue;
        const long long block = 1 + ways[target];
        if (rank <= block) {
          std::printf("%c", 'a' + character);
          advanced = true;
          if (rank == 1) {
            rank = 0;
            break;
          }
          rank -= 1;
          state = target;
        } else {
          rank -= block;
        }
      }
      if (rank == 0 || !advanced) break;
    }
    std::printf("\n");
  }
  return 0;
}

#include <cstdio>
#include <cstring>
#include <vector>

struct State {
  int length;
  int link;
  int next[26];
};

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::vector<char> text;
  while (caseCount--) {
    int textLength;
    int activityLength;
    if (std::scanf("%d %d", &textLength, &activityLength) != 2) return 0;
    text.assign(textLength + 1, '\0');
    if (std::scanf("%s", text.data()) != 1) return 0;
    std::vector<State> states(2 * textLength + 5);
    int stateCount = 1;
    int lastState = 0;
    states[0].length = 0;
    states[0].link = -1;
    std::memset(states[0].next, -1, sizeof(states[0].next));
    for (int index = 0; index < textLength; index++) {
      int character = text[index] - 'a';
      int current = stateCount++;
      states[current].length = states[lastState].length + 1;
      std::memset(states[current].next, -1, sizeof(states[current].next));
      int walker = lastState;
      while (walker != -1 && states[walker].next[character] == -1) {
        states[walker].next[character] = current;
        walker = states[walker].link;
      }
      if (walker == -1) {
        states[current].link = 0;
      } else {
        int target = states[walker].next[character];
        if (states[walker].length + 1 == states[target].length) {
          states[current].link = target;
        } else {
          int clone = stateCount++;
          states[clone] = states[target];
          states[clone].length = states[walker].length + 1;
          while (walker != -1 && states[walker].next[character] == target) {
            states[walker].next[character] = clone;
            walker = states[walker].link;
          }
          states[target].link = clone;
          states[current].link = clone;
        }
      }
      lastState = current;
    }
    int answer = 0;
    for (int state = 1; state < stateCount; state++) {
      int shortest = states[states[state].link].length + 1;
      if (shortest <= activityLength && activityLength <= states[state].length) answer++;
    }
    std::printf("%d\n", answer);
  }
  return 0;
}

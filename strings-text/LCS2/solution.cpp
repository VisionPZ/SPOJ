#include <algorithm>
#include <cstdio>
#include <cstring>

static const int maxStates = 200005;
static int transitions[maxStates][26];
static int link[maxStates];
static int longest[maxStates];
static int bestAll[maxStates];
static int bestHere[maxStates];
static int order[maxStates];
static int bucket[maxStates];
static int stateCount;
static int lastState;

static char line[100005];

static void extend(int character) {
  const int current = ++stateCount;
  longest[current] = longest[lastState] + 1;
  int position = lastState;
  while (position != -1 && transitions[position][character] == 0) {
    transitions[position][character] = current;
    position = link[position];
  }
  if (position == -1) {
    link[current] = 0;
  } else {
    const int target = transitions[position][character];
    if (longest[position] + 1 == longest[target]) {
      link[current] = target;
    } else {
      const int clone = ++stateCount;
      longest[clone] = longest[position] + 1;
      std::memcpy(transitions[clone], transitions[target], sizeof(transitions[target]));
      link[clone] = link[target];
      while (position != -1 && transitions[position][character] == target) {
        transitions[position][character] = clone;
        position = link[position];
      }
      link[target] = clone;
      link[current] = clone;
    }
  }
  lastState = current;
}

int main() {
  if (std::scanf("%100000s", line) != 1) return 0;
  const int firstLength = static_cast<int>(std::strlen(line));
  link[0] = -1;
  for (int position = 0; position < firstLength; position++) extend(line[position] - 'a');
  const int total = stateCount + 1;
  for (int state = 0; state < total; state++) bestAll[state] = longest[state];
  for (int state = 0; state < total; state++) bucket[longest[state] + 1]++;
  for (int value = 1; value <= firstLength; value++) bucket[value] += bucket[value - 1];
  for (int state = 0; state < total; state++) order[--bucket[longest[state] + 1]] = state;
  while (std::scanf("%100000s", line) == 1) {
    const int length = static_cast<int>(std::strlen(line));
    std::memset(bestHere, 0, sizeof(int) * total);
    int state = 0;
    int current = 0;
    for (int position = 0; position < length; position++) {
      const int character = line[position] - 'a';
      while (state != 0 && transitions[state][character] == 0) {
        state = link[state];
        current = longest[state];
      }
      if (transitions[state][character] != 0) {
        state = transitions[state][character];
        current++;
      } else {
        current = 0;
      }
      if (current > bestHere[state]) bestHere[state] = current;
    }
    for (int index = total - 1; index >= 0; index--) {
      const int node = order[index];
      if (link[node] == -1) continue;
      const int candidate = std::min(bestHere[node], longest[link[node]]);
      if (candidate > bestHere[link[node]]) bestHere[link[node]] = candidate;
    }
    for (int node = 0; node < total; node++) {
      if (bestHere[node] < bestAll[node]) bestAll[node] = bestHere[node];
    }
  }
  int answer = 0;
  for (int node = 1; node < total; node++) answer = std::max(answer, bestAll[node]);
  std::printf("%d\n", answer);
  return 0;
}

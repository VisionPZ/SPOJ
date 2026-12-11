#include <algorithm>
#include <cstdio>
#include <cstring>

static const int maxLength = 250005;
static const int maxStates = 2 * maxLength;

static int transitions[maxStates][26];
static int link[maxStates];
static int longest[maxStates];
static int stateCount;
static int lastState;

static char first[maxLength];
static char second[maxLength];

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
  if (std::scanf("%s %s", first, second) != 2) return 0;
  link[0] = -1;
  lastState = 0;
  for (int position = 0; first[position]; position++) extend(first[position] - 'a');
  int state = 0;
  int current = 0;
  int best = 0;
  for (int position = 0; second[position]; position++) {
    const int character = second[position] - 'a';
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
    if (current > best) best = current;
  }
  std::printf("%d\n", best);
  return 0;
}

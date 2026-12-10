#include <cstdint>
#include <cstdio>
#include <cstring>

static const int digitStates = 1000000;
static const int cursorStates = 6;
static const int totalStates = digitStates * cursorStates;
static const int powers[6] = {1, 10, 100, 1000, 10000, 100000};

static int32_t visitStamp[totalStates];
static int16_t visitDistance[totalStates];
static int32_t stampForward;
static int32_t stampBackward;
static int32_t stampCounter;

static int frontierForward[totalStates];
static int frontierBackward[totalStates];
static int nextForward[totalStates];
static int nextBackward[totalStates];

static inline int stateIndex(int digits, int cursor) {
  return digits * cursorStates + cursor;
}

static inline int forwardMove(int state, int operation) {
  const int digits = state / cursorStates;
  const int cursor = state - digits * cursorStates;
  const int digit = (digits / powers[cursor]) % 10;
  switch (operation) {
    case 0: {
      if (cursor == 0) return -1;
      const int other = digits % 10;
      if (other == digit) return -1;
      return stateIndex(digits + (other - digit) * powers[cursor] + (digit - other), cursor);
    }
    case 1: {
      if (cursor == 5) return -1;
      const int other = (digits / powers[5]) % 10;
      if (other == digit) return -1;
      return stateIndex(digits + (other - digit) * powers[cursor] + (digit - other) * powers[5], cursor);
    }
    case 2:
      if (digit == 9) return -1;
      return stateIndex(digits + powers[cursor], cursor);
    case 3:
      if (digit == 0) return -1;
      return stateIndex(digits - powers[cursor], cursor);
    case 4:
      if (cursor == 0) return -1;
      return stateIndex(digits, cursor - 1);
    default:
      if (cursor == 5) return -1;
      return stateIndex(digits, cursor + 1);
  }
}

static inline int backwardMove(int state, int operation) {
  if (operation == 0 || operation == 1) return forwardMove(state, operation);
  if (operation == 2) return forwardMove(state, 3);
  if (operation == 3) return forwardMove(state, 2);
  if (operation == 4) return forwardMove(state, 5);
  return forwardMove(state, 4);
}

static int shortest(int startDigits, int goalDigits) {
  if (startDigits == goalDigits) return 0;
  stampCounter += 1;
  stampForward = stampCounter * 2;
  stampBackward = stampForward + 1;
  int forwardCount = 0, backwardCount = 0;
  const int start = stateIndex(startDigits, 0);
  visitStamp[start] = stampForward;
  visitDistance[start] = 0;
  frontierForward[forwardCount++] = start;
  for (int cursor = 0; cursor < cursorStates; cursor++) {
    const int state = stateIndex(goalDigits, cursor);
    if (visitStamp[state] == stampBackward) continue;
    visitStamp[state] = stampBackward;
    visitDistance[state] = 0;
    frontierBackward[backwardCount++] = state;
  }
  while (forwardCount > 0 && backwardCount > 0) {
    if (forwardCount <= backwardCount) {
      int nextCount = 0;
      for (int index = 0; index < forwardCount; index++) {
        const int state = frontierForward[index];
        const int base = visitDistance[state] + 1;
        for (int operation = 0; operation < 6; operation++) {
          const int target = forwardMove(state, operation);
          if (target < 0) continue;
          if (visitStamp[target] == stampBackward) return base + visitDistance[target];
          if (visitStamp[target] == stampForward) continue;
          visitStamp[target] = stampForward;
          visitDistance[target] = static_cast<int16_t>(base);
          nextForward[nextCount++] = target;
        }
      }
      memcpy(frontierForward, nextForward, sizeof(int) * nextCount);
      forwardCount = nextCount;
    } else {
      int nextCount = 0;
      for (int index = 0; index < backwardCount; index++) {
        const int state = frontierBackward[index];
        const int base = visitDistance[state] + 1;
        for (int operation = 0; operation < 6; operation++) {
          const int target = backwardMove(state, operation);
          if (target < 0) continue;
          if (visitStamp[target] == stampForward) return base + visitDistance[target];
          if (visitStamp[target] == stampBackward) continue;
          visitStamp[target] = stampBackward;
          visitDistance[target] = static_cast<int16_t>(base);
          nextBackward[nextCount++] = target;
        }
      }
      memcpy(frontierBackward, nextBackward, sizeof(int) * nextCount);
      backwardCount = nextCount;
    }
  }
  return -1;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    char startText[8], goalText[8];
    if (std::scanf("%7s %7s", startText, goalText) != 2) break;
    int startDigits = 0, goalDigits = 0;
    for (int position = 0; position < 6; position++) {
      startDigits += (startText[position] - '0') * powers[position];
      goalDigits += (goalText[position] - '0') * powers[position];
    }
    std::printf("%d\n", shortest(startDigits, goalDigits));
  }
  return 0;
}

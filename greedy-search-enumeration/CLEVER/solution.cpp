#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>

struct State {
  int perm[6];
  int mask;
  int cursor;
  int cost;
};

struct Pattern {
  int perm[6];
  int mask;
  int cost;
};

static const int permCount = 720;
static const int maskCount = 64;
static const int cursorCount = 6;

static int factorialTable[6] = {1, 1, 2, 6, 24, 120};
static int visitedCost[permCount][maskCount][cursorCount];
static State bfsQueue[permCount * maskCount * cursorCount];
static int bestMaskCost[permCount][maskCount];
static Pattern patterns[permCount * maskCount];
static int patternCount;

static int encodePermutation(const int perm[6]) {
  int code = 0;
  for (int index = 0; index < 6; index++) {
    int smaller = 0;
    for (int right = index + 1; right < 6; right++) {
      if (perm[right] < perm[index]) smaller++;
    }
    code += smaller * factorialTable[5 - index];
  }
  return code;
}

static void decodePermutation(int code, int perm[6]) {
  int available[6] = {0, 1, 2, 3, 4, 5};
  int remaining = 6;
  for (int index = 0; index < 6; index++) {
    const int block = factorialTable[5 - index];
    const int pick = code / block;
    code %= block;
    perm[index] = available[pick];
    for (int shift = pick; shift + 1 < remaining; shift++) {
      available[shift] = available[shift + 1];
    }
    remaining--;
  }
}

static void buildPatterns() {
  std::memset(visitedCost, -1, sizeof(visitedCost));
  std::memset(bestMaskCost, -1, sizeof(bestMaskCost));
  int head = 0, tail = 0;
  State initial = {{0, 1, 2, 3, 4, 5}, 1 << 0, 0, 0};
  visitedCost[0][initial.mask][0] = 0;
  bfsQueue[tail++] = initial;

  while (head < tail) {
    const State current = bfsQueue[head++];
    for (int operation = 0; operation < 4; operation++) {
      State next = current;
      next.cost = current.cost + 1;
      if (operation == 0) {
        if (next.cursor == 0) continue;
        next.cursor--;
        next.mask |= 1 << next.perm[next.cursor];
      } else if (operation == 1) {
        if (next.cursor == 5) continue;
        next.cursor++;
        next.mask |= 1 << next.perm[next.cursor];
      } else if (operation == 2) {
        if (next.cursor == 0) continue;
        std::swap(next.perm[0], next.perm[next.cursor]);
        next.mask |= 1 << next.perm[next.cursor];
      } else {
        if (next.cursor == 5) continue;
        std::swap(next.perm[5], next.perm[next.cursor]);
        next.mask |= 1 << next.perm[next.cursor];
      }
      const int code = encodePermutation(next.perm);
      if (visitedCost[code][next.mask][next.cursor] >= 0) continue;
      visitedCost[code][next.mask][next.cursor] = next.cost;
      bfsQueue[tail++] = next;
    }
  }

  for (int code = 0; code < permCount; code++) {
    for (int mask = 0; mask < maskCount; mask++) {
      for (int cursor = 0; cursor < cursorCount; cursor++) {
        const int cost = visitedCost[code][mask][cursor];
        if (cost < 0) continue;
        if (bestMaskCost[code][mask] < 0 || cost < bestMaskCost[code][mask]) {
          bestMaskCost[code][mask] = cost;
        }
      }
    }
  }

  patternCount = 0;
  for (int code = 0; code < permCount; code++) {
    int perm[6];
    decodePermutation(code, perm);
    for (int mask = 0; mask < maskCount; mask++) {
      const int cost = bestMaskCost[code][mask];
      if (cost < 0) continue;
      bool dominated = false;
      for (int other = 0; other < maskCount; other++) {
        if (other == mask) continue;
        const int otherCost = bestMaskCost[code][other];
        if (otherCost >= 0 && (other & mask) == mask && otherCost <= cost) {
          dominated = true;
          break;
        }
      }
      if (dominated) continue;
      Pattern &entry = patterns[patternCount++];
      for (int index = 0; index < 6; index++) entry.perm[index] = perm[index];
      entry.mask = mask;
      entry.cost = cost;
    }
  }
}

static int shortest(const char startText[8], const char goalText[8]) {
  int startDigits[6];
  int goalDigits[6];
  for (int index = 0; index < 6; index++) {
    startDigits[index] = startText[index] - '0';
    goalDigits[index] = goalText[index] - '0';
  }
  int best = 1000000;
  for (int index = 0; index < patternCount; index++) {
    const Pattern &entry = patterns[index];
    int total = entry.cost;
    if (total >= best) continue;
    bool feasible = true;
    for (int position = 0; position < 6; position++) {
      const int source = entry.perm[position];
      const int difference = std::abs(startDigits[source] - goalDigits[position]);
      if (difference > 0 && ((entry.mask >> source) & 1) == 0) {
        feasible = false;
        break;
      }
      total += difference;
    }
    if (feasible && total < best) best = total;
  }
  return best;
}

int main() {
  buildPatterns();
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    char startText[8], goalText[8];
    if (std::scanf("%7s %7s", startText, goalText) != 2) break;
    std::printf("%d\n", shortest(startText, goalText));
  }
  return 0;
}

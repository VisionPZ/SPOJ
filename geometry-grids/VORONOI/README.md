# VORONOI — Revenge of Voronoi (SPOJ)

<https://www.spoj.com/problems/VORONOI/>

## Problem

Recover one generator pixel per letter from a discrete Manhattan Voronoi diagram. Ties go to the alphabetically smallest letter, and any valid generator set is accepted.

Each case gives width W and height H, followed by H rows of W lowercase letters. Two zeroes end the input. Print the case number, then each letter with its zero-based x and y, sorted alphabetically. Add a blank line after every case.

| item | bound |
|---|---|
| width W | 1 to 32 |
| height H | 1 to 32 |
| letters | lowercase a to z |
| input cases | until the line `0 0` |
| judge limit | 100 ms, 1536 MB |

A tie at the nearest distance belongs to the smaller letter, so smaller letters need weak wins and larger letters need strict wins.

Sample input:

```
4 3
ooxx
ooxx
ooxx
4 1
null
4 4
aabb
aabb
ccdd
ccdd
0 0
```

Sample output:

```
Case 1:
o 0 0
x 2 0

Case 2:
l 2 0
n 0 0
u 1 0

Case 3:
a 0 0
b 2 0
c 0 2
d 2 2

```

## Idea

Place one flag per letter so every pixel salutes its nearest flag, using rotated coordinates to turn every diamond distance bound into a simple rectangle. Because each generator lies on a pixel of its own letter and `W <= 32`, every row of candidates fits inside one 32-bit integer.

When a letter `c` is placed at `(sx, sy)`, each pixel `p` of `c` excludes a Manhattan diamond around `p` from every other letter's row masks. In the opposite direction, every pixel `q` of another letter `d` forces `d`'s generator inside a Manhattan diamond around `q`. In rotated coordinates `u = x + y` and `v = x - y`, a Manhattan diamond is an axis-aligned box `[u - r, u + r] x [v - r, v + r]`, so intersecting all diamonds for letter `d` reduces to four integer min/max bounds with zero precomputed lookup tables.

The search assigns the letter with the fewest surviving candidates first (minimum remaining values) and backtracks immediately when any domain empties. Precomputing an 8 MB mask table per grid size wastes precious milliseconds under a 100 ms limit, whereas row bitmasks plus `(u, v)` box intersection fit in L1 cache and start solving immediately.

Takeaway: intersect Manhattan balls as `(u, v)` rectangles, filter 32-bit row masks in place, and branch on the smallest domain.

## Why It Works

1. A generator at its own pixel has distance zero there, so every generator must lie on a pixel of its own letter.
2. For a pixel `p` of letter `c` and another letter `d`, `dist(p, s_d) >= dist(p, s_c)` when `c < d` and `dist(p, s_d) > dist(p, s_c)` when `c > d`; `excludeBall` clears the forbidden Manhattan ball from each row mask directly.
3. For a pixel `q` of letter `d`, `dist(q, s_d) <= dist(q, s_c) - (c < d)`.
4. Under `u = x + y` and `v = x - y`, `|x - qx| + |y - qy| <= r` is equivalent to `qu - r <= u <= qu + r` and `qv - r <= v <= qv + r`.
5. Intersecting these intervals across all pixels of `d` produces one `[minU, maxU] x [minV, maxV]` box, which projects to one contiguous bit range `[xLo, xHi]` per row `y`.
6. Ordering medium-sized regions by minimum eccentricity (maximum Manhattan distance to any pixel of the same region, computed in O(N) via `minU/maxU/minV/maxV`) tries central generators first.

| term | meaning |
|---|---|
| `candidateMasks` | 32-bit row masks of surviving candidate cells per letter |
| `greaterMask` | cells allowed for letters alphabetically after `currentLetter` |
| `lesserMask` | cells allowed for letters alphabetically before `currentLetter` |
| `minU, maxU, minV, maxV` | intersection of rotated Manhattan-ball bounds for `futureLetter` |
| `pickLetter` | chooses the unassigned letter with the fewest set bits |

Worked trace on Sample 1 (`4 x 3`, left half `o`, right half `x`):

```
initial: o has columns 0..1 (6 cells), x has columns 2..3 (6 cells)
try o at (0, 0):
  x pixels require dist(q, s_x) < dist(q, (0,0)) -> s_x in columns 2..3
  o pixels forbid dist(p, s_x) < dist(p, (0,0)) -> x survives at (2, 0)
place x at (2, 0): all letters assigned -> Case 1: o 0 0, x 2 0
```

## Code

**Buffered IO and row-mask helpers.** Fast `fread`/`fwrite` buffers handle multiple cases, and `rangeMask` builds a contiguous bitmask for any column span `[xLo, xHi]`.

```cpp
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

using namespace std;

static constexpr int maxLetters = 26;
static constexpr int maxSide = 32;
static constexpr size_t ioBufferSize = 1 << 17;

struct Pixel {
  int16_t x;
  int16_t y;
  int16_t u;
  int16_t v;
};

static int currentWidth = 0;
static int currentHeight = 0;
static uint32_t rowFullMask = 0;
static vector<Pixel> cellLetters[maxLetters];
static vector<int> siteOrder[maxLetters];
static uint32_t candidateMasks[maxLetters][maxSide];
static uint32_t savedMasks[maxLetters][maxLetters][maxSide];
static int savedLetters[maxLetters][maxLetters];
static int chosenSites[maxLetters];
static bool assignedLetter[maxLetters];
static int remainingLetters = 0;

static inline uint32_t rangeMask(int xLo, int xHi) {
  if (xLo > xHi) {
    return 0U;
  }
  return static_cast<uint32_t>(((2ULL << (xHi - xLo)) - 1ULL) << xLo);
}
```

Using `2ULL << (xHi - xLo)` avoids 32-bit shift overflow when a full 32-column row is masked.

**Eccentricity ordering and domain helpers.** Medium regions sort candidates by exact Manhattan eccentricity in linear time via `(u, v)` extrema, and `excludeBall` clears a diamond row by row.

```cpp
static inline int candidateCount(int letter) {
  int total = 0;
  for (int row = 0; row < currentHeight; ++row) {
    total += __builtin_popcount(candidateMasks[letter][row]);
  }
  return total;
}

static int pickLetter() {
  int bestLetter = -1;
  int bestCount = 1 << 30;
  for (int letter = 0; letter < maxLetters; ++letter) {
    if (assignedLetter[letter]) {
      continue;
    }
    int count = candidateCount(letter);
    if (count < bestCount) {
      bestCount = count;
      bestLetter = letter;
      if (count <= 1) {
        break;
      }
    }
  }
  return bestLetter;
}

static inline void excludeBall(uint32_t* mask, int px, int py, int radius) {
  if (radius < 0) {
    return;
  }
  int yLo = max(0, py - radius);
  int yHi = min(currentHeight - 1, py + radius);
  for (int row = yLo; row <= yHi; ++row) {
    int rem = radius - abs(row - py);
    int xLo = max(0, px - rem);
    int xHi = min(currentWidth - 1, px + rem);
    mask[row] &= ~rangeMask(xLo, xHi);
  }
}
```

`__builtin_popcount` counts surviving candidates in at most 32 hardware instructions.

**Forward-checking search.** Each tried site excludes diamonds for `currentLetter`'s pixels and intersects `(u, v)` boxes for every unassigned `futureLetter`.

```cpp
static bool searchSites(int depth) {
  if (remainingLetters == 0) {
    return true;
  }
  int currentLetter = pickLetter();
  if (currentLetter < 0) {
    return false;
  }

  bool hasGreater = false;
  bool hasLesser = false;
  for (int letter = 0; letter < maxLetters; ++letter) {
    if (letter != currentLetter && !assignedLetter[letter]) {
      if (letter > currentLetter) {
        hasGreater = true;
      } else {
        hasLesser = true;
      }
    }
  }

  uint32_t greaterMask[maxSide];
  uint32_t lesserMask[maxSide];

  for (int siteCell : siteOrder[currentLetter]) {
    int sy = siteCell / currentWidth;
    int sx = siteCell % currentWidth;
    if ((candidateMasks[currentLetter][sy] & (1U << sx)) == 0U) {
      continue;
    }

    if (hasGreater) {
      for (int row = 0; row < currentHeight; ++row) {
        greaterMask[row] = rowFullMask;
      }
    }
    if (hasLesser) {
      for (int row = 0; row < currentHeight; ++row) {
        lesserMask[row] = rowFullMask;
      }
    }

    for (const Pixel& px : cellLetters[currentLetter]) {
      int dist = abs(px.x - sx) + abs(px.y - sy);
      if (hasGreater) {
        excludeBall(greaterMask, px.x, px.y, dist - 1);
      }
      if (hasLesser) {
        excludeBall(lesserMask, px.x, px.y, dist);
      }
    }

    bool feasible = true;
    int futureIndex = 0;
    for (int futureLetter = 0; futureLetter < maxLetters; ++futureLetter) {
      if (futureLetter == currentLetter || assignedLetter[futureLetter]) {
        continue;
      }
      int bias = (currentLetter < futureLetter) ? 1 : 0;
      int minU = -1000;
      int maxU = 1000;
      int minV = -1000;
      int maxV = 1000;
      for (const Pixel& px : cellLetters[futureLetter]) {
        int rad = abs(px.x - sx) + abs(px.y - sy) - bias;
        if (rad < 0) {
          minU = 1;
          maxU = 0;
          break;
        }
        int loU = px.u - rad;
        int hiU = px.u + rad;
        int loV = px.v - rad;
        int hiV = px.v + rad;
        if (loU > minU) minU = loU;
        if (hiU < maxU) maxU = hiU;
        if (loV > minV) minV = loV;
        if (hiV < maxV) maxV = hiV;
        if (minU > maxU || minV > maxV) {
          break;
        }
      }

      if (minU > maxU || minV > maxV) {
        feasible = false;
        break;
      }

      const uint32_t* baseMask = (futureLetter > currentLetter) ? greaterMask : lesserMask;
      uint32_t nextMask[maxSide];
      uint32_t anyBit = 0U;
      for (int row = 0; row < currentHeight; ++row) {
        int xLo = max({0, minU - row, minV + row});
        int xHi = min({currentWidth - 1, maxU - row, maxV + row});
        uint32_t bits = candidateMasks[futureLetter][row] & baseMask[row] & rangeMask(xLo, xHi);
        nextMask[row] = bits;
        anyBit |= bits;
      }

      if (anyBit == 0U) {
        feasible = false;
        break;
      }

      savedLetters[depth][futureIndex] = futureLetter;
      for (int row = 0; row < currentHeight; ++row) {
        savedMasks[depth][futureIndex][row] = candidateMasks[futureLetter][row];
        candidateMasks[futureLetter][row] = nextMask[row];
      }
      ++futureIndex;
    }

    if (feasible) {
      chosenSites[currentLetter] = siteCell;
      assignedLetter[currentLetter] = true;
      --remainingLetters;
      if (searchSites(depth + 1)) {
        return true;
      }
      ++remainingLetters;
      assignedLetter[currentLetter] = false;
      chosenSites[currentLetter] = -1;
    }

    for (int undoIndex = 0; undoIndex < futureIndex; ++undoIndex) {
      int undoLetter = savedLetters[depth][undoIndex];
      for (int row = 0; row < currentHeight; ++row) {
        candidateMasks[undoLetter][row] = savedMasks[depth][undoIndex][row];
      }
    }
  }

  return false;
}
```

Empty `(u, v)` boxes abort the pixel loop immediately, and only modified domains are saved and restored.

## Complexity

Let `C = W * H <= 1024` and `K <= 26` be the number of present letters.

| phase | time | space |
|---|---|---|
| case setup and eccentricity order | O(C) | O(C) |
| per-node forward check | O(C + K * H) | O(K^2 * H) static trail |
| total | O(nodes * (C + K * H)) | O(K^2 * H) |

Precomputing full distance-ball bitmasks costs O(C^2 * (W + H)) time and 8 MB per distinct grid size, whereas `(u, v)` box intersection plus 32-bit row masks eliminates all precomputation and fits in L1 cache.

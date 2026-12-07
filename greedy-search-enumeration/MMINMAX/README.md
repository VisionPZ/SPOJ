# MMINMAX — Minimax Triangulation (SPOJ)

<https://www.spoj.com/problems/MMINMAX/>

## Problem

Cut a simple polygon into triangles using straight cuts between its own corners, then report the smallest area the biggest triangle can have.

The polygon may be dented. A cut between two corners is legal only when the whole cut stays inside the polygon. A dent can rule out a cut that looks short. No corner is added and none is moved.

The input starts with the scenario count. Each scenario gives the corner count m, then m corner pairs in border order. Print one line per scenario with the minimax area.

| item | bound |
|---|---|
| scenarios | positive integer |
| corners m | 3 to 49 |
| coordinates x and y | 0 to 10000 |
| output shape | one area per scenario, one decimal digit |
| judge limit | 1000 ms, 1536 MB |

A slicing uses m minus three cuts and produces m minus two triangles.

Sample input:

```
1
6
7 0
6 2
9 5
3 5
0 3
1 1
```

Sample output:

```
9.0
```

The sample holds one dented hexagon, and its best slicing keeps the biggest triangle at area 9.

## Idea

Slicing the polygon is like scoring a cake: each straight cut has to stay inside the cake, and each cut turns one piece into two.

The program is an interval dynamic program over the border order. A cut from corner i to corner j is legal when the open segment misses every other corner and every border edge. The cut also has to leave each end through the inside angle. The table `bestMaxAreas` holds the smallest possible biggest triangle for the border chain from i to j. Each entry tries every `splitVertex` between its two ends and keeps the smallest of the maxima.

One chain costs one scan over its interior corners, so a whole scenario costs O(m^3). Listing every slicing instead costs a Catalan number of cases, which is far past m = 49.

The takeaway: pay the cubic price once for the cut table and the interval table, never a Catalan number of slicings.

## Why It Works

1. A border chain from corner i to corner j plus the cut from i to j bounds a smaller simple polygon. Every slicing of that chain splits it into one triangle (i, k, j) and two shorter chains.
2. A cut is legal exactly when the open segment misses every corner, misses every border edge, and leaves both ends inside the local interior angle. Those tests use integer cross products only.
3. When all three sides of a triangle are legal cuts, the triangle lies inside the polygon. A simple polygon has no hole, so a closed triangle built on legal cuts cannot wrap around outside area.
4. Each entry therefore takes the maximum of the new triangle and the two shorter chains, then the minimum over every split. Induction on chain length makes that minimum optimal.
5. Twice an area is an integer cross product, so every answer is a multiple of 0.5 and a single decimal digit is exact.

The table maps each name to its role in the driver.

| term | meaning |
|---|---|
| `chordIsLegal` | table of legal cuts, filled once per scenario |
| `chordLeavesIntoInterior` | inside-angle test at one end of a cut |
| `bestMaxAreas` | smallest biggest doubled area per border chain |
| `unreachableArea` | sentinel larger than any legal triangle |
| `spanLength` | border steps covered by the current chain |
| `splitVertex` | corner that becomes the tip of the triangle |

Each name above appears in the driver with the same role.

The example below comes from the sample hexagon and was printed by the test oracle.

| triangle | doubled area |
|---|---|
| corners 0, 1, 5 | 11 |
| corners 1, 2, 3 | 18 |
| corners 1, 3, 5 | 18 |
| corners 3, 4, 5 | 8 |

The four doubled areas add to 55, which is the doubled area of the hexagon, so the slicing covers the shape exactly. The largest value is 18, and 18 divided by 2 gives the printed 9.0.

The cut from corner 0 to corner 2 has midpoint (8, 2.5), which sits outside the hexagon, so `chordIsLegalTest` rejects it. The cut from corner 0 to corner 3 is legal, yet the best slicing does not use it, because the table compares every option.

## Code

Input sits in one growing buffer and a hand scanner reads the integers.

```cpp
void readWholeInput() {
  inputCapacity = 1 << 16;
  inputBuffer = static_cast<char*>(std::malloc(inputCapacity));
  for (;;) {
    if (inputLength == inputCapacity) {
      inputCapacity *= 2;
      inputBuffer = static_cast<char*>(std::realloc(inputBuffer, inputCapacity));
    }
    size_t got = std::fread(inputBuffer + inputLength, 1, inputCapacity - inputLength, stdin);
    if (got == 0) break;
    inputLength += got;
  }
}

int64_t nextInteger() {
  while (scanPos < inputLength) {
    char current = inputBuffer[scanPos];
    if ((current >= '0' && current <= '9') || current == '-') break;
    ++scanPos;
  }
  bool isNegative = false;
  if (scanPos < inputLength && inputBuffer[scanPos] == '-') {
    isNegative = true;
    ++scanPos;
  }
  int64_t value = 0;
  while (scanPos < inputLength) {
    char current = inputBuffer[scanPos];
    if (current < '0' || current > '9') break;
    value = value * 10 + (current - '0');
    ++scanPos;
  }
  return isNegative ? -value : value;
}
```

The buffer doubles as it fills, so the read stays linear. The scanner skips any byte that is not a digit or a minus sign, so spaces, tabs, `CRLF` and blank lines need no special case.

Output collects into one block buffer and one write sends it.

```cpp
void appendNumber(int64_t value) {
  char digits[24];
  int digitCount = 0;
  if (value == 0) digits[digitCount++] = '0';
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  if (outputLength + digitCount + 3 > flushBlockBytes) flushOutput();
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
}

void appendLine(int64_t doubledArea) {
  appendNumber(doubledArea / 2);
  outputBuffer[outputLength++] = '.';
  outputBuffer[outputLength++] = (doubledArea % 2 == 0) ? '0' : '5';
  outputBuffer[outputLength++] = '\n';
}
```

`flushBlockBytes` caps memory at 128 KiB. `appendLine` prints the doubled area with a zero or a five in the single decimal place, so no floating point step is needed.

Three integer predicates decide how two segments meet.

```cpp
inline int64_t orientationValue(int64_t firstX, int64_t firstY, int64_t secondX, int64_t secondY,
                                int64_t thirdX, int64_t thirdY) {
  return (secondX - firstX) * (thirdY - firstY) - (secondY - firstY) * (thirdX - firstX);
}

inline bool pointOnSegment(int64_t firstX, int64_t firstY, int64_t secondX, int64_t secondY,
                           int64_t pointX, int64_t pointY) {
  if (orientationValue(firstX, firstY, secondX, secondY, pointX, pointY) != 0) return false;
  return pointX >= (firstX < secondX ? firstX : secondX) &&
         pointX <= (firstX > secondX ? firstX : secondX) &&
         pointY >= (firstY < secondY ? firstY : secondY) &&
         pointY <= (firstY > secondY ? firstY : secondY);
}

inline bool segmentsIntersect(int64_t firstX, int64_t firstY, int64_t secondX, int64_t secondY,
                              int64_t thirdX, int64_t thirdY, int64_t fourthX, int64_t fourthY) {
  int64_t firstSide = orientationValue(firstX, firstY, secondX, secondY, thirdX, thirdY);
  int64_t secondSide = orientationValue(firstX, firstY, secondX, secondY, fourthX, fourthY);
  if ((firstSide > 0 && secondSide > 0) || (firstSide < 0 && secondSide < 0)) return false;
  int64_t thirdSide = orientationValue(thirdX, thirdY, fourthX, fourthY, firstX, firstY);
  int64_t fourthSide = orientationValue(thirdX, thirdY, fourthX, fourthY, secondX, secondY);
  if ((thirdSide > 0 && fourthSide > 0) || (thirdSide < 0 && fourthSide < 0)) return false;
  if (firstSide != 0 && secondSide != 0 && thirdSide != 0 && fourthSide != 0) return true;
  if (firstSide == 0 && pointOnSegment(firstX, firstY, secondX, secondY, thirdX, thirdY)) return true;
  if (secondSide == 0 && pointOnSegment(firstX, firstY, secondX, secondY, fourthX, fourthY)) return true;
  if (thirdSide == 0 && pointOnSegment(thirdX, thirdY, fourthX, fourthY, firstX, firstY)) return true;
  if (fourthSide == 0 && pointOnSegment(thirdX, thirdY, fourthX, fourthY, secondX, secondY)) return true;
  return false;
}
```

`orientationValue` is a cross product, so a zero means three points are collinear. `segmentsIntersect` reports a touching contact as well as a crossing, and a legal cut must avoid both.

A cut passes when it clears every border edge and leaves both ends into the interior.

```cpp
inline int previousVertexOf(int vertexCount, int vertexIndex) {
  return vertexIndex == 0 ? vertexCount - 1 : vertexIndex - 1;
}

inline int nextVertexAfter(int vertexCount, int vertexIndex) {
  int nextVertex = vertexIndex + 1;
  return nextVertex == vertexCount ? 0 : nextVertex;
}

bool chordLeavesIntoInterior(int vertexCount, int fromVertex, int targetVertex) {
  int previousVertex = previousVertexOf(vertexCount, fromVertex);
  int nextVertex = nextVertexAfter(vertexCount, fromVertex);
  int64_t turnValue = orientationValue(
      vertexXs[previousVertex], vertexYs[previousVertex],
      vertexXs[fromVertex], vertexYs[fromVertex],
      vertexXs[nextVertex], vertexYs[nextVertex]);
  int64_t nextSide = orientationValue(
      vertexXs[fromVertex], vertexYs[fromVertex],
      vertexXs[nextVertex], vertexYs[nextVertex],
      vertexXs[targetVertex], vertexYs[targetVertex]);
  int64_t previousSide = orientationValue(
      vertexXs[previousVertex], vertexYs[previousVertex],
      vertexXs[fromVertex], vertexYs[fromVertex],
      vertexXs[targetVertex], vertexYs[targetVertex]);
  if (turnValue > 0) return nextSide > 0 && previousSide > 0;
  if (turnValue < 0) return nextSide >= 0 || previousSide >= 0;
  return previousSide > 0;
}

bool chordIsLegalTest(int vertexCount, int firstVertex, int secondVertex) {
  int nextAfterFirst = nextVertexAfter(vertexCount, firstVertex);
  int nextAfterSecond = nextVertexAfter(vertexCount, secondVertex);
  if (nextAfterFirst == secondVertex || nextAfterSecond == firstVertex) return true;
  int64_t firstX = vertexXs[firstVertex];
  int64_t firstY = vertexYs[firstVertex];
  int64_t secondX = vertexXs[secondVertex];
  int64_t secondY = vertexYs[secondVertex];
  int forwardSpan = secondVertex - firstVertex;
  if (forwardSpan == 2 || forwardSpan == vertexCount - 2) {
    int middleVertex = nextAfterFirst;
    if (pointOnSegment(firstX, firstY, secondX, secondY,
                       vertexXs[middleVertex], vertexYs[middleVertex])) return false;
  }
  int64_t chordMinX = firstX < secondX ? firstX : secondX;
  int64_t chordMaxX = firstX > secondX ? firstX : secondX;
  int64_t chordMinY = firstY < secondY ? firstY : secondY;
  int64_t chordMaxY = firstY > secondY ? firstY : secondY;
  for (int edgeStart = 0; edgeStart < vertexCount; ++edgeStart) {
    if (edgeStart == firstVertex || edgeStart == secondVertex) continue;
    int edgeEnd = nextVertexAfter(vertexCount, edgeStart);
    if (edgeEnd == firstVertex || edgeEnd == secondVertex) continue;
    if (edgeMaxXs[edgeStart] < chordMinX || edgeMinXs[edgeStart] > chordMaxX) continue;
    if (edgeMaxYs[edgeStart] < chordMinY || edgeMinYs[edgeStart] > chordMaxY) continue;
    if (segmentsIntersect(firstX, firstY, secondX, secondY,
                          vertexXs[edgeStart], vertexYs[edgeStart],
                          vertexXs[edgeEnd], vertexYs[edgeEnd])) return false;
  }
  return chordLeavesIntoInterior(vertexCount, firstVertex, secondVertex) &&
         chordLeavesIntoInterior(vertexCount, secondVertex, firstVertex);
}
```

`chordLeavesIntoInterior` reads the turn at one end. A convex corner keeps the wedge between its two edges. A reflex corner keeps everything except the outside wedge, and a straight corner keeps one half plane.

The corner list is flipped when the border runs clockwise.

```cpp
void solveScenario(int vertexCount) {
  int64_t signedArea2 = 0;
  for (int vertexIndex = 0; vertexIndex < vertexCount; ++vertexIndex) {
    int nextVertex = vertexIndex + 1;
    if (nextVertex == vertexCount) nextVertex = 0;
    signedArea2 += vertexXs[vertexIndex] * vertexYs[nextVertex] -
                  vertexXs[nextVertex] * vertexYs[vertexIndex];
  }
  if (signedArea2 < 0) {
    for (int leftIndex = 0, rightIndex = vertexCount - 1; leftIndex < rightIndex;
         ++leftIndex, --rightIndex) {
      int64_t swapValue = vertexXs[leftIndex];
      vertexXs[leftIndex] = vertexXs[rightIndex];
      vertexXs[rightIndex] = swapValue;
      swapValue = vertexYs[leftIndex];
      vertexYs[leftIndex] = vertexYs[rightIndex];
      vertexYs[rightIndex] = swapValue;
    }
  }
```

One counterclockwise order lets every angle test share a single sign convention. The flip is an array swap, so it costs one pass.

Each legal pair is tested once, then both tables start from the sentinel.

```cpp
  bool isStrictlyConvex = true;
  for (int vertexIndex = 0; vertexIndex < vertexCount; ++vertexIndex) {
    int nextVertex = vertexIndex + 1;
    if (nextVertex == vertexCount) nextVertex = 0;
    int followingVertex = nextVertex + 1;
    if (followingVertex == vertexCount) followingVertex = 0;
    if (orientationValue(vertexXs[vertexIndex], vertexYs[vertexIndex],
                         vertexXs[nextVertex], vertexYs[nextVertex],
                         vertexXs[followingVertex], vertexYs[followingVertex]) <= 0)
      isStrictlyConvex = false;
    edgeMinXs[vertexIndex] = vertexXs[vertexIndex] < vertexXs[nextVertex]
                                 ? vertexXs[vertexIndex] : vertexXs[nextVertex];
    edgeMaxXs[vertexIndex] = vertexXs[vertexIndex] > vertexXs[nextVertex]
                                 ? vertexXs[vertexIndex] : vertexXs[nextVertex];
    edgeMinYs[vertexIndex] = vertexYs[vertexIndex] < vertexYs[nextVertex]
                                 ? vertexYs[vertexIndex] : vertexYs[nextVertex];
    edgeMaxYs[vertexIndex] = vertexYs[vertexIndex] > vertexYs[nextVertex]
                                 ? vertexYs[vertexIndex] : vertexYs[nextVertex];
  }
  for (int firstVertex = 0; firstVertex < vertexCount; ++firstVertex) {
    for (int secondVertex = firstVertex + 1; secondVertex < vertexCount; ++secondVertex) {
      chordIsLegal[firstVertex][secondVertex] = isStrictlyConvex
          ? true
          : chordIsLegalTest(vertexCount, firstVertex, secondVertex);
    }
  }
  for (int firstVertex = 0; firstVertex < vertexCount; ++firstVertex) {
    for (int secondVertex = firstVertex + 1; secondVertex < vertexCount; ++secondVertex) {
      bestMaxAreas[firstVertex][secondVertex] = unreachableArea;
    }
  }
  for (int leftVertex = 0; leftVertex + 1 < vertexCount; ++leftVertex) {
    bestMaxAreas[leftVertex][leftVertex + 1] = 0;
  }
```

A strictly convex polygon makes every pair a legal cut, so the cut table fills in one pass. The boxes `edgeMinXs`, `edgeMaxXs`, `edgeMinYs` and `edgeMaxYs` skip border edges that cannot reach the cut.

Chains grow by span, and each split tries the two shorter chains.

```cpp
  for (int spanLength = 2; spanLength < vertexCount; ++spanLength) {
    for (int leftVertex = 0; leftVertex + spanLength < vertexCount; ++leftVertex) {
      int rightVertex = leftVertex + spanLength;
      if (!chordIsLegal[leftVertex][rightVertex]) continue;
      int64_t smallestMaximum = unreachableArea;
      for (int splitVertex = leftVertex + 1; splitVertex < rightVertex; ++splitVertex) {
        if (!chordIsLegal[leftVertex][splitVertex]) continue;
        if (!chordIsLegal[splitVertex][rightVertex]) continue;
        int64_t candidate = doubledTriangleArea(leftVertex, splitVertex, rightVertex);
        if (bestMaxAreas[leftVertex][splitVertex] > candidate)
          candidate = bestMaxAreas[leftVertex][splitVertex];
        if (bestMaxAreas[splitVertex][rightVertex] > candidate)
          candidate = bestMaxAreas[splitVertex][rightVertex];
        if (candidate < smallestMaximum) smallestMaximum = candidate;
      }
      bestMaxAreas[leftVertex][rightVertex] = smallestMaximum;
    }
  }
  appendLine(bestMaxAreas[0][vertexCount - 1]);
}
```

Shorter chains are ready before longer chains ask for them. The final entry covers the whole polygon, and `appendLine` writes it.

## Complexity

Per scenario the work splits into cut tests and table fills.

| phase | time | space |
|---|---|---|
| input read | one pass over the bytes | one doubling buffer |
| cut table | m squared pairs times m border tests | one m squared flag table |
| interval table | O(m^3) split trials | one m squared area table |
| output | one line per scenario | one 128 KiB block |

The cut tests and the split loop both stay inside the cubic bound.

| measure | Big O |
|---|---|
| time per scenario | O(m^3) |
| space per scenario | O(m^2) |
| time for the whole input | O(scenarios times m cubed) |

At m = 49 the cut table tests 1176 corner pairs and the interval table tries 18424 split triples. Enumerating every slicing instead grows with the Catalan number of m, which is far larger. A cross product over coordinates up to 10000 peaks near 2 times 10^8, so a 64-bit integer holds every intermediate value.

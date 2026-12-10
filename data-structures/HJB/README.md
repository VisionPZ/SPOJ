# HJB — Segmentation (SPOJ)
<https://www.spoj.com/problems/HJB/>

## Problem

Count pairs of non-overlapping segments where the first lies before the second and its minimum is at most the second minimum. Return the count modulo 1000000007.

Input has one case: a length `n`, then `n` array values. Output one integer, the goodness of the array.

| item | bound |
|---|---|
| length n | 1 to 500000 |
| value A_i | 0 to 1000000000 |
| answer | modulo 1000000007 |
| judge limit | 2000 ms, 1536 MB |

The array length drives the design, since the number of segments grows quadratically.

Cost target: O(n log n) time and O(n) memory for `n` up to 500000.

Sample input:

```
5
5 3 0 9 8
```

Sample output:

```
21
```

## Idea

Each boundary between two array cells splits the array into a left part and a right part. Picture a turnstile: count left segments that have already entered, then match them with right segments that start at the boundary.

A monotonic stack groups segments by their minimum value. In one scan, each group is created once and removed once, so there are O(n) groups. A Fenwick tree over compressed values counts right segments whose minimum is large enough.

The sweep needs left counts for every boundary and right groups at that boundary. The count of right segments depends on the boundary, so the program stores it as a quadratic function of the boundary index. Each stack group contributes one linear piece to that function.

Trying all segment pairs costs O(n⁴). The stack and tree reduce the work to O(n log n).

Takeaway: group segments by minimum, then count eligible pairs with a sweep.

## Why It Works

1. A segment ending at b has a minimum equal to one of the values on the increasing stack after position b.
2. A stack group stores a minimum rank and the number of segments with that minimum.
3. Each group is created once, then popped once, so both scans produce O(n) groups.
4. A left group is active for a range of ending positions. Its contribution to a boundary c is a linear function of c until its range ends, then constant.
5. Summing those linear pieces gives a quadratic prefix function for each value rank.
6. A right group is active for a range of starting positions. Its contribution is the quadratic function at the range end minus the value immediately before the range start.
7. Two radix passes on 16-bit digits order positions by value, so ranks come from one linear pass over that order.
8. Modulo arithmetic keeps every term below 64-bit even when products reach n².

| term | meaning |
|---|---|
| `ranks` | compressed value rank of each array entry |
| `LeftEvent` | change of slope and constant at one boundary |
| `RightEvent` | right group and the sign of its prefix term |
| `coefficientTree` | Fenwick tree of slope, linear and constant terms |
| `goodness` | accumulated answer modulo `ANSWER_MOD` |

The sample splits at each left segment end. Each split counts the left segments that end there against every right segment that starts later.

```
A = [5, 3, 0, 9, 8]
left ends at 1: left min 5, right minima 9 and 8 -> 3 pairs
left ends at 2: left min 3, right minima 9 and 8 -> 6 pairs
left ends at 3: left min 0, right minima 9 and 8 -> 9 pairs
left ends at 4: left min 9, right minimum 8 -> 3 pairs
left ends at 5: no right segment -> 0 pairs
total = 3 + 6 + 9 + 3 + 0 = 21
```

Equal values use strict pops in one scan and tie-break implicitly, so each segment maps to exactly one group.

## Code

**Input and helpers.** One read pass, a widening buffer, and two modular reductions.

```cpp
#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdint>
#include <vector>
#include <algorithm>

static const int ANSWER_MOD = 1000000007;
static const int HALF_MOD = 500000004;
static const int RADIX_BITS = 16;
static const int RADIX_SIZE = 1 << RADIX_BITS;
static const int RADIX_MASK = RADIX_SIZE - 1;
```

`FastInput` reads the whole of standard input with `fread`, then scans bytes with `nextInt`. The digit check keeps the parser correct for spaces, tabs and newlines, and the sign branch keeps it correct if a negative value ever appears.

```cpp
struct FastInput {
  std::vector<unsigned char> buffer;
  size_t cursor = 0;

  void readAll() {
    buffer.reserve(1 << 22);
    unsigned char chunk[1 << 16];
    size_t count;
    while ((count = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
      buffer.insert(buffer.end(), chunk, chunk + count);
    }
    buffer.push_back(0);
  }

  long long nextInt() {
    while (cursor < buffer.size() &&
           (buffer[cursor] < '0' || buffer[cursor] > '9') &&
           buffer[cursor] != '-') {
      ++cursor;
    }
    bool negative = false;
    if (cursor < buffer.size() && buffer[cursor] == '-') {
      negative = true;
      ++cursor;
    }
    long long value = 0;
    while (cursor < buffer.size() &&
           buffer[cursor] >= '0' && buffer[cursor] <= '9') {
      value = value * 10 + (buffer[cursor] - '0');
      ++cursor;
    }
    return negative ? -value : value;
  }
};
```

**Event records.** Two event types connect the scans to the sweep, and `Polynomial` holds one Fenwick entry.

```cpp
struct LeftEvent {
  int valueRank;
  int deltaSlope;
  int nextEvent;
  long long deltaConstant;
};

struct RightEvent {
  int valueRank;
  int groupCount;
  int sign;
  int nextEvent;
};

struct Polynomial {
  long long slope;
  long long linear;
  long long constant;
};
```

**Compression.** Values map to ranks from 1 upward, and `reduceMod` returns a non-negative residue.

```cpp
static void sortByDigit(const std::vector<int>& values,
                        const std::vector<int>& source,
                        std::vector<int>& target,
                        std::vector<int>& bucket,
                        int shift, int itemCount) {
  std::fill(bucket.begin(), bucket.end(), 0);
  for (int position = 0; position < itemCount; ++position) {
    int digit = (values[source[position]] >> shift) & RADIX_MASK;
    bucket[digit + 1] += 1;
  }
  for (int index = 1; index <= RADIX_SIZE; ++index) {
    bucket[index] += bucket[index - 1];
  }
  for (int position = 0; position < itemCount; ++position) {
    int item = source[position];
    int digit = (values[item] >> shift) & RADIX_MASK;
    target[bucket[digit]] = item;
    bucket[digit] += 1;
  }
}

static long long reduceMod(long long value) {
  long long remainder = value % ANSWER_MOD;
  if (remainder < 0) {
    remainder += ANSWER_MOD;
  }
  return remainder;
}
```

**Read and rank.** The count guards the degenerate case, and two stable passes sort positions by value in linear time.

```cpp
int main() {
  FastInput input;
  input.readAll();
  int elementCount = static_cast<int>(input.nextInt());
  if (elementCount <= 0) {
    fputs("0\n", stdout);
    return 0;
  }

  std::vector<int> values(elementCount);
  for (int elementIndex = 0; elementIndex < elementCount; ++elementIndex) {
    values[elementIndex] = static_cast<int>(input.nextInt());
  }

  std::vector<int> order(elementCount);
  std::vector<int> scratchOrder(elementCount);
  std::vector<int> bucket(RADIX_SIZE + 2);
  for (int position = 0; position < elementCount; ++position) {
    order[position] = position;
  }
  sortByDigit(values, order, scratchOrder, bucket, 0, elementCount);
  sortByDigit(values, scratchOrder, order, bucket, RADIX_BITS, elementCount);

  std::vector<int> ranks(elementCount);
  int uniqueCount = 0;
  int previousValue = -1;
  for (int position = 0; position < elementCount; ++position) {
    int item = order[position];
    int currentValue = values[item];
    if (currentValue != previousValue) {
      ++uniqueCount;
      previousValue = currentValue;
    }
    ranks[item] = uniqueCount;
  }
```

**Event storage.** Events live in one flat array per side, with the next index as a link. Each insert is O(1) and no nested sequence is needed. Times past the last boundary are dropped because the sweep never reaches them.

```cpp
  std::vector<int> leftHead(elementCount + 4, -1);
  std::vector<int> rightHead(elementCount + 4, -1);
  std::vector<LeftEvent> leftEvents(2 * elementCount + 2);
  std::vector<RightEvent> rightEvents(2 * elementCount + 2);
  int leftEventCount = 0;
  int rightEventCount = 0;

  auto addLeftEvent = [&](int eventTime, int valueRank, int deltaSlope,
                          long long deltaConstant) {
    if (eventTime > elementCount) {
      return;
    }
    LeftEvent& slot = leftEvents[leftEventCount];
    slot.valueRank = valueRank;
    slot.deltaSlope = deltaSlope;
    slot.deltaConstant = deltaConstant;
    slot.nextEvent = leftHead[eventTime];
    leftHead[eventTime] = leftEventCount;
    ++leftEventCount;
  };

  auto addRightEvent = [&](int eventTime, int valueRank, int groupCount,
                           int sign) {
    if (eventTime > elementCount) {
      return;
    }
    RightEvent& slot = rightEvents[rightEventCount];
    slot.valueRank = valueRank;
    slot.groupCount = groupCount;
    slot.sign = sign;
    slot.nextEvent = rightHead[eventTime];
    rightHead[eventTime] = rightEventCount;
    ++rightEventCount;
  };
```

**Left scan.** A forward stack creates left events. Popped groups keep their counts inside the new group. Two events per group mark when its slope begins and when it flattens.

```cpp
  std::vector<int> stackValues(elementCount);
  std::vector<int> stackCounts(elementCount);
  std::vector<int> stackStarts(elementCount);
  int stackTop = 0;
  for (int boundary = 0; boundary < elementCount; ++boundary) {
    int currentRank = ranks[boundary];
    int groupCount = 1;
    while (stackTop > 0 && stackValues[stackTop - 1] > currentRank) {
      --stackTop;
      int oldRank = stackValues[stackTop];
      int oldCount = stackCounts[stackTop];
      int firstBoundary = stackStarts[stackTop];
      int lastBoundary = boundary - 1;
      addLeftEvent(firstBoundary + 2, oldRank, oldCount,
                   -1LL * oldCount * (firstBoundary + 1));
      addLeftEvent(lastBoundary + 2, oldRank, -oldCount,
                   1LL * oldCount * (lastBoundary + 2));
      groupCount += oldCount;
    }
    stackValues[stackTop] = currentRank;
    stackCounts[stackTop] = groupCount;
    stackStarts[stackTop] = boundary;
    ++stackTop;
  }
  while (stackTop > 0) {
    --stackTop;
    int lastBoundary = elementCount - 1;
    int firstBoundary = stackStarts[stackTop];
    addLeftEvent(firstBoundary + 2, stackValues[stackTop], stackCounts[stackTop],
                 -1LL * stackCounts[stackTop] * (firstBoundary + 1));
    addLeftEvent(lastBoundary + 2, stackValues[stackTop], -stackCounts[stackTop],
                 1LL * stackCounts[stackTop] * (lastBoundary + 2));
  }
```

**Right scan.** A backward stack creates right events. Each right group has an active range of starting positions. Two events subtract the prefix value before the range and add it at the end.

```cpp
  std::vector<int> rightValues(elementCount);
  std::vector<int> rightCounts(elementCount);
  std::vector<int> rightStarts(elementCount);
  int rightTop = 0;
  for (int position = elementCount - 1; position >= 0; --position) {
    int currentRank = ranks[position];
    int groupCount = 1;
    while (rightTop > 0 && rightValues[rightTop - 1] > currentRank) {
      --rightTop;
      int oldRank = rightValues[rightTop];
      int oldCount = rightCounts[rightTop];
      int creationIndex = rightStarts[rightTop];
      int firstStart = position + 2;
      int lastStart = creationIndex + 1;
      if (firstStart - 1 >= 1) {
        addRightEvent(firstStart - 1, oldRank, oldCount, -1);
      }
      addRightEvent(lastStart, oldRank, oldCount, 1);
      groupCount += oldCount;
    }
    rightValues[rightTop] = currentRank;
    rightCounts[rightTop] = groupCount;
    rightStarts[rightTop] = position;
    ++rightTop;
  }
  while (rightTop > 0) {
    --rightTop;
    addRightEvent(rightStarts[rightTop] + 1, rightValues[rightTop],
                  rightCounts[rightTop], 1);
  }
```

**Fenwick polynomial.** One tree stores the three coefficients of the quadratic prefix function. The stored function is twice the prefix sum, so all coefficients stay integral. Updates are point adds, and a query sums ranks up to the needed value.

```cpp
  int treeSize = uniqueCount + 3;
  std::vector<Polynomial> coefficientTree(treeSize + 2);
  int treeLength = static_cast<int>(coefficientTree.size());

  auto addCoefficients = [&](int valueRank, long long slopeDelta,
                             long long linearDelta, long long constantDelta) {
    for (int cursor = valueRank; cursor < treeLength; cursor += cursor & -cursor) {
      coefficientTree[cursor].slope += slopeDelta;
      coefficientTree[cursor].linear += linearDelta;
      coefficientTree[cursor].constant += constantDelta;
    }
  };

  auto updatePolynomial = [&](int valueRank, int deltaSlope,
                              long long deltaConstant, int eventTime) {
    long long slopeDelta = deltaSlope;
    if (slopeDelta < 0) {
      slopeDelta += ANSWER_MOD;
    }
    long long linearDelta = reduceMod(static_cast<long long>(deltaSlope) +
                                      2LL * deltaConstant);
    long long constantDelta =
        reduceMod(-1LL * deltaSlope * eventTime * (eventTime - 1) +
                  2LL * deltaConstant * (1 - eventTime));
    addCoefficients(valueRank, slopeDelta, linearDelta, constantDelta);
  };
```

**Final sweep.** Time moves left to right, applying events and accumulating pairs. Left events are applied before right queries at the same time. `timeSquared` is computed once per boundary, and one modular reduction per query restores the true prefix count.

```cpp
  long long goodness = 0;
  for (int boundary = 1; boundary <= elementCount; ++boundary) {
    for (int leftCursor = leftHead[boundary]; leftCursor != -1;
         leftCursor = leftEvents[leftCursor].nextEvent) {
      LeftEvent& currentEvent = leftEvents[leftCursor];
      updatePolynomial(currentEvent.valueRank, currentEvent.deltaSlope,
                       currentEvent.deltaConstant, boundary);
    }
    long long timeSquared =
        (1LL * boundary * boundary) % ANSWER_MOD;
    for (int rightCursor = rightHead[boundary]; rightCursor != -1;
         rightCursor = rightEvents[rightCursor].nextEvent) {
      RightEvent& currentEvent = rightEvents[rightCursor];
      long long slope = 0;
      long long linear = 0;
      long long constant = 0;
      for (int cursor = currentEvent.valueRank; cursor > 0;
           cursor -= cursor & -cursor) {
        slope += coefficientTree[cursor].slope;
        linear += coefficientTree[cursor].linear;
        constant += coefficientTree[cursor].constant;
      }
      slope = reduceMod(slope);
      linear = reduceMod(linear);
      constant = reduceMod(constant);
      long long prefixTotal =
          (slope * timeSquared + linear * boundary + constant) % ANSWER_MOD;
      long long weight = reduceMod(1LL * currentEvent.groupCount *
                                   currentEvent.sign * HALF_MOD);
      goodness = (goodness + weight * prefixTotal) % ANSWER_MOD;
    }
  }

  printf("%lld\n", goodness);
  return 0;
}
```

## Complexity

Both stacks create O(n) events, and each event costs one logarithmic tree update.

| phase | time | space |
|---|---|---|
| input and ranking | O(n) radix passes | values, ranks, order |
| left and right stacks | O(n) amortized | O(n) events |
| sweep and Fenwick | O(n log n) | one tree of three coefficients |
| output | one line | constant |

The sweep dominates, with O(n log n) time and O(n) space.

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

Enumerating all segment pairs costs O(n⁴). Grouping by minimum turns the count into a small number of events.

Takeaway: one sweep over boundaries and one tree over values solve the whole array.

# LSORT — Sorting is not easy (SPOJ)

<https://www.spoj.com/problems/LSORT/>

## Problem

Remove one element at a time from a permutation and push it onto the left or the
right of a growing sequence. The final sequence must be 1 to N. Each removal
costs its position times the step number; minimize the total cost.

Input: T, then for each case N and a permutation of 1 to N. Output: one minimum
total cost per case.

| Item | Bound |
|---|---|
| Test cases T | T ≤ 10 |
| Permutation size N | 1 ≤ N ≤ 1000 |
| Step cost | position × step number |
| Judge limit | 1 s, 1536 MB |
| Judge languages | C++ (gcc 8.3) only |

N = 1000 makes a quadratic method necessary.

The sample case:

```
1
4
4 1 3 2
```

```
15
```

## Idea

Notice that the final sequence fixes a split point. Values up to k land on the
left and must be removed from large to small. Values above k land on the right
and must be removed from small to large. Like taking books off a shelf from
either end, each step removes the current smallest or largest unused value.

A dynamic program over removed value intervals tracks both ends at once. Each
state stores the best cost after removing a contiguous block of values. Trying
every split and every interleaving separately would grow exponentially.

| Step | Cost |
|---|---|
| Build rank table | O(N²) |
| Fill interval states | O(N²) states, two transitions each |
| Answer one case | one table cell |

One quadratic pass replaces the exponential search.

## Why It Works

1. Left insertions prepend, so left values must be placed in decreasing order.
   Right insertions append, so right values must be placed in increasing order.
2. Hence some split k separates the left values 1 to k from the right values
   k+1 to N.
3. After any number of steps, the removed values form one interval [low, high].
   The next removal is either low minus one or high plus one.
4. The rank of a removed value is one plus the count of remaining values before
   it in the original permutation. `beforeCount` supplies those counts in
   constant time.
5. Adding the step number times that rank to the best previous state gives the
   optimal cost for the new interval. The interval [1, N] holds the answer.

| Term | Meaning |
|---|---|
| `positionOf` | original position of each value |
| `beforeCount` | values ≤ b that sit before a given value |
| `bestCost` | minimum cost after removing [low, high] |
| `stepNumber` | size of the removed interval plus one |

The table names the arrays that carry the proof into code.

Script-traced optimal steps for the sample permutation 4 1 3 2:

```
step 1 remove 3 at position 3 cost 3    remaining 4 1 2
step 2 remove 4 at position 1 cost 2    remaining 1 2
step 3 remove 2 at position 2 cost 6    remaining 1
step 4 remove 1 at position 1 cost 4    remaining empty
total 15
```

The left insertions are 2 then 1, and the right insertions are 3 then 4.

## Code

**Input reader.** One buffer and a hand scanner read every integer.

```cpp
static const long long infinityCost = (1LL << 60);
static const int bufferBytes = 1 << 18;

static char inputBuffer[bufferBytes];
static int inputLength = 0;
static int inputPos = 0;

static int nextChar() {
  if (inputPos >= inputLength) {
    inputLength = (int)fread(inputBuffer, 1, bufferBytes, stdin);
    inputPos = 0;
    if (inputLength == 0) return -1;
  }
  return inputBuffer[inputPos++];
}

static int nextInt() {
  int ch = nextChar();
  while (ch != -1 && (ch < '0' || ch > '9')) ch = nextChar();
  int value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + ch - 48;
    ch = nextChar();
  }
  return value;
}
```

The scanner skips separators and never writes per token.

**Rank table.** Count preceding values for every value and boundary.

```cpp
  int caseCount = nextInt();
  string outputBuffer;
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int elementCount = nextInt();
    int stride = elementCount + 2;
    vector<int> positionOf(elementCount + 1, 0);
    for (int index = 1; index <= elementCount; ++index) {
      int value = nextInt();
      positionOf[value] = index;
    }
    vector<int> beforeCount(stride * stride, 0);
    for (int value = 1; value <= elementCount; ++value) {
      int running = 0;
      int rowBase = value * stride;
      for (int boundary = 1; boundary <= elementCount; ++boundary) {
        if (positionOf[boundary] < positionOf[value]) ++running;
        beforeCount[rowBase + boundary] = running;
      }
    }
```

A flat array replaces nested sequences and keeps indexing arithmetic simple.

**Interval DP.** Expand the removed interval, then emit the answer in blocks.

```cpp
    vector<long long> bestCost(stride * stride, infinityCost);
    for (int value = 1; value <= elementCount; ++value) {
      bestCost[value * stride + value] = positionOf[value];
    }
    for (int span = 1; span < elementCount; ++span) {
      for (int low = 1; low <= elementCount - span + 1; ++low) {
        int high = low + span - 1;
        long long current = bestCost[low * stride + high];
        if (current >= infinityCost) continue;
        int stepNumber = span + 1;
        if (low > 1) {
          int value = low - 1;
          int rank = 1 + beforeCount[value * stride + low - 2] +
            (positionOf[value] - 1 - beforeCount[value * stride + high]);
          long long candidate = current + (long long)stepNumber * rank;
          int targetIndex = (low - 1) * stride + high;
          if (candidate < bestCost[targetIndex]) bestCost[targetIndex] = candidate;
        }
        if (high < elementCount) {
          int value = high + 1;
          int rank = 1 + beforeCount[value * stride + low - 1] +
            (positionOf[value] - 1 - beforeCount[value * stride + high + 1]);
          long long candidate = current + (long long)stepNumber * rank;
          int targetIndex = low * stride + high + 1;
          if (candidate < bestCost[targetIndex]) bestCost[targetIndex] = candidate;
        }
      }
    }
    char digits[32];
    long long answer = bestCost[stride + elementCount];
    int digitCount = 0;
    do { digits[digitCount++] = char('0' + answer % 10); answer /= 10; } while (answer > 0);
    while (digitCount > 0) outputBuffer.push_back(digits[--digitCount]);
    outputBuffer.push_back('\n');
    if ((int)outputBuffer.size() >= bufferBytes) {
      fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
  }
```

The first removal costs its original position. The final state [1, N] holds the answer.

## Complexity

The two flat tables dominate memory, and the DP dominates time.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input buffer |
| Rank table | O(N²) | N² counts |
| Interval DP | O(N²) | N² costs |
| Output | one write per 256 KiB block | block buffer |

Ten cases at N = 1000 stay inside one second.

| Measure | Big O |
|---|---|
| Time | O(N²) per case |
| Space | O(N²) per case |

Searching every split and interleaving costs exponential time, far above this
quadratic sweep.

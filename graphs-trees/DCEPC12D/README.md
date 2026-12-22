# DCEPC12D — Dazzling Pearls (SPOJ)

https://www.spoj.com/problems/DCEPC12D/

## Problem

You have a circular bracelet of `N` colored pearls numbered `0` to `N - 1`.
Array `A` stores pearl color values and array `B` stores integer weights.
Find the lexicographically smallest arrangement with maximum elegance factor `E`.
Then output the fewest swaps at circular distance `D` to reach it, or `-1`.

Elegance factor:

```text
E = sum (i = 1 to N - 1) of (A[i] - A[i - 1]) * B[i]
```

Each move swaps two pearls at indices `i` and `(i + D) mod N`.
The desired arrangement is always the lexicographically smallest arrangement with maximum `E`, even if no sequence of moves reaches it.

Input contains `T` test cases.
Each test case gives `N` and `D`, then `N` integers for `A`, then `N` integers for `B`.
Output prints one integer per test case: the minimum move count, or `-1`.

The table below lists the problem constraints and judge limits.

| Parameter | Limit |
|---|---|
| `T` | `1 <= T <= 5` |
| `N` | `2 <= N <= 14` |
| `D` | `1 <= D <= N - 1` |
| `A[i]` | `1 <= A[i] <= 1000000`, at most 3 distinct values |
| `B[i]` | `0 <= B[i] <= 1000000` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every input stays within 3 distinct colors and fits in 32-bit signed integers.

Sample input:

```text
1
5 1
2 3 4 2 3
0 0 0 0 0
```

Sample output:

```text
3
```

## Idea

Rewrite `E` as one weight times each pearl slot, like assigning prices to slots before sliding tiles around separate tracks.
Sorting the values and pairing them with sorted `(weight, index)` pairs fixes the unique target arrangement in `O(N log N)` time.
Swaps at distance `D` split the bracelet into `gcd(N, D)` independent cycles.
Bidirectional BFS (breadth-first search meeting from both ends) solves each cycle over at most `252,252` states instead of `14!` permutations.

A naive search tries every permutation and single-ended BFS scans the whole state layer unnecessarily.
This split finds the target directly and shrinks the search frontier drastically on every cycle.

## Why It Works

1. Expanding the sum for `E` isolates the coefficient of each position `A[i]`.
   Position `0` has coefficient `-B[1]`, every middle position `i` has `B[i] - B[i + 1]`, and position `N - 1` has `B[N - 1]`.
   Notice `B[0]` never appears in `E`.
2. By the rearrangement inequality, `E` reaches its maximum if and only if `weights[i] < weights[j]` implies `target[i] <= target[j]`.
   That rule locks the multiset of values assigned to every equal-weight group.
3. Within each equal-weight group, placing smaller values at smaller indices leaves `E` unchanged and produces the unique lexicographically smallest target.
4. Adding `D mod N` repeatedly splits indices `0` to `N - 1` into `cycleCount = gcd(N, D)` disjoint cycles.
   Each cycle has length `cycleLength = N / cycleCount`.
   No move crosses between two cycles, so the target is reachable if and only if every cycle holds matching color counts.
5. Each cycle contains at most 3 distinct colors and length at most `14`, so it has at most `14! / (5! * 5! * 4!) = 252,252` states.
   Encoding each color as a base-3 digit maps every state to an integer below `3^14 = 4,782,969`.
6. Expanding the smaller frontier one full layer at a time keeps both marked sets disjoint at exact distances `fwdDist` and `bwdDist`.
   The first edge meeting the opposite stamp guarantees the shortest path length `fwdDist + bwdDist + 1`.

The table below gives the weight coefficient of every slot.

| Position `i` | Coefficient `weights[i]` | Range |
|---|---|---|
| `i = 0` | `-B[1]` | `[-10^6, 0]` |
| `1 <= i <= N - 2` | `B[i] - B[i + 1]` | `[-10^6, 10^6]` |
| `i = N - 1` | `B[N - 1]` | `[0, 10^6]` |

Every coefficient fits inside a standard 32-bit signed integer with no overflow.

Consider the worked example `A = [3, 1, 2, 1, 3, 2]` and `B = [99, 2, 10, 4, 4, 1]`.
The table below maps each slot to its weight, sorted rank, and target pearl.

| Index `i` | `A[i]` | `weights[i]` | Sorted Order Rank | `target[i]` |
|---|---|---|---|---|
| `0` | `3` | `-2` | `1` | `1` |
| `1` | `1` | `-8` | `0` | `1` |
| `2` | `2` | `6` | `5` | `3` |
| `3` | `1` | `0` | `2` | `2` |
| `4` | `3` | `3` | `4` | `3` |
| `5` | `2` | `1` | `3` | `2` |

Sorting `A` gives `[1, 1, 2, 2, 3, 3]`, and ordering indices by `(weights[i], i)` gives `[1, 0, 3, 5, 4, 2]`.
Assigning values in that order yields `target = [1, 1, 3, 2, 3, 2]` with `E = 19` (while the starting bracelet scores `9`).
For `D = 1`, all 6 pearls share one cycle and 3 swaps reach `target`.
Swap `(0, 1)` gives `[1, 3, 2, 1, 3, 2]`, `(2, 3)` gives `[1, 3, 1, 2, 3, 2]`, and `(1, 2)` gives `[1, 1, 3, 2, 3, 2]`.
For `D = 2`, the 2 cycles cover indices `{0, 2, 4}` and `{1, 3, 5}`.
Cycle `0` holds `[3, 2, 3]` instead of `[1, 3, 3]`, so the answer is `-1`.

## Code

Block-buffered input and output avoid per-number stream overhead.

```cpp
static int nextByte() {
    if (inputPos == inputEnd) {
        inputEnd = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
        inputPos = 0;
        if (inputEnd == 0) {
            return -1;
        }
    }
    return (int)inputBuffer[inputPos++];
}
```

`nextByte` refills the `64 KiB` input buffer with one `fread` call and returns `-1` at EOF.

```cpp
static void flushOutput() {
    if (outputPos > 0) {
        size_t written = fwrite(outputBuffer, 1, outputPos, stdout);
        (void)written;
        outputPos = 0;
    }
}
```

`flushOutput` writes the buffered output in one `fwrite` call before the program exits or when the buffer fills.

```cpp
static int nextInt() {
    int ch = nextByte();
    while (ch >= 0 && (ch < '0' || ch > '9')) {
        ch = nextByte();
    }
    int value = 0;
    while (ch >= '0' && ch <= '9') {
        value = value * 10 + (ch - '0');
        ch = nextByte();
    }
    return value;
}
```

`nextInt` skips spaces, tabs, blank lines, and carriage returns, reads leading zeros cleanly, and stops at EOF without needing a trailing newline.
All inputs are non-negative, so no sign branch is required.

```cpp
        (void)nextInt();
        int prevWeight = nextInt();
        weights[0] = -prevWeight;
        for (int pos = 2; pos < pearlCount; ++pos) {
            int curWeight = nextInt();
            weights[pos - 1] = prevWeight - curWeight;
            prevWeight = curWeight;
        }
        weights[pearlCount - 1] = prevWeight;
```

This loop discards `B[0]` and builds `weights[0..pearlCount - 1]` in one pass of `pearlCount - 1` iterations.
It runs in `O(N)` time and avoids storing the raw `B` array.

```cpp
        for (int pos = 1; pos < pearlCount; ++pos) {
            int keyIndex = orderIndices[pos];
            int keyWeight = weights[keyIndex];
            int scanPos = pos - 1;
            while (scanPos >= 0) {
                int otherIndex = orderIndices[scanPos];
                int otherWeight = weights[otherIndex];
                if (otherWeight > keyWeight || (otherWeight == keyWeight && otherIndex > keyIndex)) {
                    orderIndices[scanPos + 1] = otherIndex;
                    --scanPos;
                } else {
                    break;
                }
            }
            orderIndices[scanPos + 1] = keyIndex;
        }
```

Insertion sort orders indices by `(weights[i], i)` in `O(N^2)` worst case with `N <= 14`.
Breaking weight ties by index forces the lexicographically smallest target within every equal-weight group.

```cpp
        for (int cycleStart = 0; cycleStart < cycleCount; ++cycleStart) {
            int cycleStartColors[MAX_PEARLS];
            int cycleTargetColors[MAX_PEARLS];
            int countDiff[3];
            countDiff[0] = 0;
            countDiff[1] = 0;
            countDiff[2] = 0;

            int pearlIndex = cycleStart;
            for (int step = 0; step < cycleLength; ++step) {
                int startColor = startColors[pearlIndex];
                int targetColor = targetColors[pearlIndex];
                cycleStartColors[step] = startColor;
                cycleTargetColors[step] = targetColor;
                ++countDiff[startColor];
                --countDiff[targetColor];
                pearlIndex += swapDistance;
                if (pearlIndex >= pearlCount) {
                    pearlIndex -= pearlCount;
                }
            }

            if (countDiff[0] != 0 || countDiff[1] != 0 || countDiff[2] != 0) {
                possible = false;
                break;
            }
            totalMoves += minCycleSwaps(cycleLength, cycleStartColors, cycleTargetColors);
        }
```

Each cycle steps by `swapDistance` modulo `pearlCount` using one subtraction instead of `%`.
Checking `countDiff` rejects impossible targets immediately before any search runs.

```cpp
static int minCycleSwaps(int cycleLength, const int* startColors, const int* targetColors) {
    unsigned int startCode = 0;
    unsigned int targetCode = 0;
    for (int pos = 0; pos < cycleLength; ++pos) {
        startCode += (unsigned int)startColors[pos] * powerOfThree[pos];
        targetCode += (unsigned int)targetColors[pos] * powerOfThree[pos];
    }
    if (startCode == targetCode) {
        return 0;
    }
    if (cycleLength == 2) {
        return 1;
    }

    if (currentStamp >= 254) {
        memset(visitMark, 0, sizeof(visitMark));
        currentStamp = 0;
    }
    currentStamp = (unsigned char)(currentStamp + 2);
    unsigned char fwdStamp = currentStamp;
    unsigned char bwdStamp = (unsigned char)(currentStamp + 1);
```

This setup encodes both endpoints as base-3 integers and handles trivial cycles in `O(L)` time.
Incrementing `currentStamp` by `2` reuses the `4.8 MB` table across cycles without clearing it.

```cpp
            for (int pos = 0; pos < cycleLength; ++pos) {
                int diff = digits[nextIndex[pos]] - digits[pos];
                if (diff == 0) {
                    continue;
                }
                unsigned int nextCode = (unsigned int)((int)code + diff * stepDiff[pos]);
                unsigned char mark = visitMark[nextCode];
                if (mark == otherStamp) {
                    return fwdDist + bwdDist + 1;
                }
                if (mark != myStamp) {
                    visitMark[nextCode] = myStamp;
                    nxtQueue[nxtSize++] = nextCode;
                }
            }
```

Each adjacent swap updates the base-3 code in constant time via `diff * stepDiff[pos]`.
Skipping `diff == 0` avoids futile same-color swaps, and hitting `otherStamp` returns the exact distance.

## Complexity

Total cost per test case is dominated by bidirectional BFS over at most `252,252` reachable states in the largest cycle.

The table below lists time and space cost by phase.

| Phase | Time | Space |
|---|---|---|
| Bulk I/O and weight pass | `O(N)` per case | `128 KiB` static buffers |
| Target arrangement | `O(N^2)` per case (`N <= 14`) | `O(N)` |
| Cycle decomposition | `O(N)` per case | `O(N)` |
| Bidirectional BFS | `O(V * L)` worst case (`V <= 252,252`, `L <= 14`) | `O(3^N)` (~`8.9 MB`) |
| Total per test case | `O(N^2 + V * L)` | `O(3^N)` |

One-byte generation stamps keep memory small while two ping-pong queues bound frontier storage to `260,000` entries each.
In contrast, brute-force permutation search costs `O(N!)` transitions and misses the time limit on large bracelets.

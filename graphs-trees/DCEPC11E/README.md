# DCEPC11E — Easy Password (SPOJ)

<https://www.spoj.com/problems/DCEPC11E/>

## Problem

You are given two binary trees of single digits (0 to 9): an old tree and a restricted tree. You must rearrange the digit values inside the old tree so no node shares both its root-to-node left/right path and its digit with a node in the restricted tree. Reading both trees in level order (root first, then each level left to right) turns each tree into an integer, and the goal is the smallest absolute difference between the old integer and a valid new integer, or `-1` if no valid arrangement exists.

Input starts with `t`, the number of test cases. Each case gives `n` and `m` (node counts of the old and restricted trees), `n` old node values, `n` lines of `left right` child indices (0-based, `-1` for absent), then `m` restricted node values and `m` child lines. Output one integer per case: the minimum difference, or `-1`.

The table summarizes the problem bounds.

| item | bound |
|---|---|
| test cases `T` | 1 to 50 |
| old tree nodes `n` | 1 to 18 |
| node values | 0 to 9 |
| judge limits | 0.5 s, 1536 MB, 50000 B source |

Every restricted tree node count `m` is supported dynamically without assuming `m <= 18`.

Sample:

```
1
3 3
5 4 8
1 2
-1 -1
-1 -1
5 1 8
1 2
-1 -1
-1 -1
```

Output:

```
63
```

## Idea

Think of filling seating charts where each seat bans at most one jersey number. Walk both trees together in level order to list the old digits and the single banned digit for each seat, then check if a valid seating exists with a 10-digit count inequality. Build the closest valid number above the old integer and the closest one below it, then return the smaller gap; this avoids checking all `n!` permutations.

Each candidate uses at most 18 positions and 10 digits per step, so one case takes constant work once the trees are read.

## Why It Works

1. A binary tree has at most one node at each left/right path from the root, so every old tree position forbids at most one digit.
2. Reading in level order pairs each tree node with a fixed power of 10, so the difference equals `|oldNumber - newNumber|`.
3. A remaining multiset of digits (`digitCount`) can fill remaining seats (`forbiddenCount`) if and only if `digitCount[d] + forbiddenCount[d] <= remainingPositions` holds for every digit `d` in `0..9`.
4. By Hall's Marriage Theorem, any subset of two or more distinct digit values connects to every seat because no seat forbids two different digits.
5. Only two candidates can minimize `|oldNumber - newNumber|`: the smallest valid integer above `oldNumber`, and the largest valid integer below it.
6. Each candidate matches the longest feasible prefix, changes the next digit by the smallest valid step in its direction, and fills the suffix greedily while keeping the count inequality true.
7. Numbers with up to 18 digits split cleanly into two 9-digit `unsigned long` halves (`highPart` and `lowPart` with base `10^9`), avoiding 64-bit extensions and overflow.

The table maps each core term to its role.

| term | meaning |
|---|---|
| `oldDigits` | level-order digits of the old tree |
| `forbiddenDigits` | banned digit at each level-order position, or `-1` |
| `digitCount` | remaining copies of each digit `0..9` |
| `forbiddenCount` | remaining positions banning each digit `0..9` |
| `BigNumber` | base-`10^9` pair `(highPart, lowPart)` for exact 18-digit math |

Tracing the sample gives `oldDigits = [5, 4, 8]` (`548`) and `forbiddenDigits = [5, 1, 8]`.

| step | choice | result |
|---|---|---|
| feasibility | `digitCount[d] + forbiddenCount[d] <= 3` for all `d` | feasible |
| `maxMatchLength` | index 0 has `5 == 5` | `0` |
| higher candidate | start with `8 > 5`, then smallest valid suffix `4, 5` | `845` (diff `297`) |
| lower candidate | start with `4 < 5`, then largest valid suffix `8, 5` | `485` (diff `63`) |
| minimum gap | `min(297, 63)` | `63` |

Choosing the lower candidate gives `63`, matching the sample output.

## Code

Hall's feasibility check runs in 10 comparisons.

```cpp
bool canComplete(const int digitCount[DIGIT_BASE],
                 const int forbiddenCount[DIGIT_BASE],
                 int remainingPositions) {
    for (int digit = 0; digit < DIGIT_BASE; ++digit) {
        if (digitCount[digit] + forbiddenCount[digit] > remainingPositions) {
            return false;
        }
    }
    return true;
}
```

The candidate builder finds the longest matching prefix, picks the closest valid digit, and fills the tail greedily.

```cpp
bool buildClosestCandidate(const int oldDigits[],
                           const int forbiddenDigits[],
                           const int initialDigitCount[DIGIT_BASE],
                           const int initialForbiddenCount[DIGIT_BASE],
                           int nodeCount,
                           int maxMatchLength,
                           bool seekHigher,
                           int candidateDigits[]) {
    int prefixDigitCount[MAX_OLD_NODES + 1][DIGIT_BASE];
    int prefixForbiddenCount[MAX_OLD_NODES + 1][DIGIT_BASE];
    std::memcpy(prefixDigitCount[0], initialDigitCount, sizeof(prefixDigitCount[0]));
    std::memcpy(prefixForbiddenCount[0], initialForbiddenCount, sizeof(prefixForbiddenCount[0]));
    for (int pos = 0; pos < maxMatchLength; ++pos) {
        std::memcpy(prefixDigitCount[pos + 1], prefixDigitCount[pos], sizeof(prefixDigitCount[0]));
        std::memcpy(prefixForbiddenCount[pos + 1], prefixForbiddenCount[pos], sizeof(prefixForbiddenCount[0]));
        --prefixDigitCount[pos + 1][oldDigits[pos]];
        if (forbiddenDigits[pos] >= 0) {
            --prefixForbiddenCount[pos + 1][forbiddenDigits[pos]];
        }
    }

    for (int prefixLen = maxMatchLength; prefixLen >= 0; --prefixLen) {
        if (prefixLen >= nodeCount) {
            continue;
        }
        int remainingPositions = nodeCount - prefixLen - 1;
        int remDigitCount[DIGIT_BASE];
        int remForbiddenCount[DIGIT_BASE];
        std::memcpy(remDigitCount, prefixDigitCount[prefixLen], sizeof(remDigitCount));
        std::memcpy(remForbiddenCount, prefixForbiddenCount[prefixLen], sizeof(remForbiddenCount));
        if (forbiddenDigits[prefixLen] >= 0) {
            --remForbiddenCount[forbiddenDigits[prefixLen]];
        }

        int step = seekHigher ? 1 : -1;
        int startDigit = oldDigits[prefixLen] + step;
        int chosenDigit = -1;
        for (int digit = startDigit; digit >= 0 && digit < DIGIT_BASE; digit += step) {
            if (digit == forbiddenDigits[prefixLen] || remDigitCount[digit] <= 0) {
                continue;
            }
            --remDigitCount[digit];
            if (canComplete(remDigitCount, remForbiddenCount, remainingPositions)) {
                chosenDigit = digit;
                break;
            }
            ++remDigitCount[digit];
        }
        if (chosenDigit < 0) {
            continue;
        }

        for (int pos = 0; pos < prefixLen; ++pos) {
            candidateDigits[pos] = oldDigits[pos];
        }
        candidateDigits[prefixLen] = chosenDigit;

        int fillStart = seekHigher ? 0 : DIGIT_BASE - 1;
        for (int pos = prefixLen + 1; pos < nodeCount; ++pos) {
            --remainingPositions;
            if (forbiddenDigits[pos] >= 0) {
                --remForbiddenCount[forbiddenDigits[pos]];
            }
            for (int digit = fillStart; digit >= 0 && digit < DIGIT_BASE; digit += step) {
                if (digit == forbiddenDigits[pos] || remDigitCount[digit] <= 0) {
                    continue;
                }
                --remDigitCount[digit];
                if (canComplete(remDigitCount, remForbiddenCount, remainingPositions)) {
                    candidateDigits[pos] = digit;
                    break;
                }
                ++remDigitCount[digit];
            }
        }
        return true;
    }
    return false;
}
```

Splitting an 18-digit sequence at the last nine digits avoids 32-bit overflow during parsing and subtraction.

```cpp
BigNumber digitsToBigNumber(const int digits[], int nodeCount) {
    BigNumber value;
    value.highPart = 0UL;
    value.lowPart = 0UL;
    int splitPoint = nodeCount > static_cast<int>(MAX_DIGIT_SPLIT)
        ? nodeCount - static_cast<int>(MAX_DIGIT_SPLIT)
        : 0;
    for (int idx = 0; idx < splitPoint; ++idx) {
        value.highPart = value.highPart * 10UL + static_cast<unsigned long>(digits[idx]);
    }
    for (int idx = splitPoint; idx < nodeCount; ++idx) {
        value.lowPart = value.lowPart * 10UL + static_cast<unsigned long>(digits[idx]);
    }
    return value;
}
```

Both trees use in-degree root lookup so non-zero root indices work cleanly, and a single breadth-first walk pairs matching paths.

```cpp
    while (head < tail) {
        int oldNode = oldQueue[head];
        int resNode = resQueue[head];
        oldDigits[head] = oldValues[oldNode];
        forbiddenDigits[head] = resNode >= 0 ? resValues[static_cast<std::size_t>(resNode)] : -1;
        ++head;

        int nextOldLeft = oldLeft[oldNode];
        if (nextOldLeft >= 0 && nextOldLeft < oldNodeCount && tail < oldNodeCount) {
            int nextResLeft = -1;
            if (resNode >= 0) {
                int candidate = resLeft[static_cast<std::size_t>(resNode)];
                if (candidate >= 0 && candidate < resNodeCount) {
                    nextResLeft = candidate;
                }
            }
            oldQueue[tail] = nextOldLeft;
            resQueue[tail] = nextResLeft;
            ++tail;
        }

        int nextOldRight = oldRight[oldNode];
        if (nextOldRight >= 0 && nextOldRight < oldNodeCount && tail < oldNodeCount) {
            int nextResRight = -1;
            if (resNode >= 0) {
                int candidate = resRight[static_cast<std::size_t>(resNode)];
                if (candidate >= 0 && candidate < resNodeCount) {
                    nextResRight = candidate;
                }
            }
            oldQueue[tail] = nextOldRight;
            resQueue[tail] = nextResRight;
            ++tail;
        }
    }
```

Buffered `fread` input and `fwrite` output avoid per-token stream overhead.

## Complexity

Let `D = 10` be the alphabet size of decimal digits.

| phase | time | space |
|---|---|---|
| read trees and find roots | `O(n + m)` | `O(n + m)` |
| paired level-order walk | `O(n)` | `O(n)` |
| build higher and lower candidates | `O(n^2 * D^2)` | `O(n * D)` |
| total per case | `O(n + m + n^2 * D^2)` | `O(n + m)` |

| measure | Big O |
|---|---|
| time | `O(n + m + n^2 * D^2)` per case |
| space | `O(n + m)` |

Enumerating all permutations would take `O(n!)` time, whereas the count-check construction finishes in a few thousand integer operations per case.

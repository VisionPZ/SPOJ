# G11184 — Jolly Grado 11 (SPOJ)

<https://www.spoj.com/problems/G11184/>

## Problem

A sequence is a jolly jumper when the absolute gaps between neighboring values cover every distance from `1` through one less than the sequence length.

Input gives one case per line: a count `n` and then `n` integers. A line whose count is `0` ends the input. Print `Jolly` or `Not jolly` for each case line.

Constraints and judge limits:

| item | bound |
|---|---|
| sequence length | 1 to 2999 |
| sequence elements | signed 64-bit integers |
| judge languages | C, C++, Java, Python 3 (no Nim) |
| judge limit | 1000 ms, 1536 MB |

Sample input and output:

```
4 1 4 2 3
5 1 4 2 -1 6
0
```

```
Jolly
Not jolly
```

The first line has gaps `3, 2, 1`. The second line has gaps `3, 2, 3, 7`, so it repeats `3` and misses `1`.

## Idea

Check each gap off on a checklist numbered from `1` to `m - 1`, like ticking attendance numbers on a class list. Here `m` is the number of sequence values on the line. A zero gap, a gap past the end of the list, or a repeated gap fails the case.

Read each line as its own case and take `m` from the values that follow the count on that line. The leading count is not used as the length. Judge lines can carry a count that disagrees with the number of values written after it.

One pass over the values does the work, at `O(1)` per value. Sorting the gaps would cost `O(m log m)` per line.

## Why It Works

1. A line with `m` values has `m - 1` gaps. The line is jolly exactly when those gaps are the distinct values `1 .. m - 1`.
2. A gap of `0` or a gap at least `m` can never belong to that set, so the case fails at once.
3. A repeated gap leaves another required value missing, so a duplicate mark fails the case.
4. The marker table is cleared for exactly `m` slots on every line, so no mark survives into the next line.

Key identifiers in the program:

| term | meaning |
|---|---|
| `headerValue` | first number on a line, used only to detect the `0` terminator |
| `sequenceValues` | values read after the header on the current line |
| `valueCount` | number of values on the current line, the `m` above |
| `seenDifferences` | marker table for gaps already seen on this line |
| `distinctCount` | number of distinct valid gaps found |

Worked trace, generated from the sample and one judge-shaped line:

| line | values after header | gaps | verdict |
|---|---|---|---|
| `4 1 4 2 3` | `1, 4, 2, 3` | `3, 2, 1` | `Jolly` |
| `5 1 4 2 -1 6` | `1, 4, 2, -1, 6` | `3, 2, 3, 7` | `Not jolly` |
| `5 0 1 -1 2` | `0, 1, -1, 2` | `1, 2, 3` | `Jolly` |

The third line shows the rule. Its header says `5`, yet four values follow. The four values have gaps `1, 2, 3`, which is the full set for `m = 4`.

## Code

**Line splitter.** `main` finds one line at a time, reads its header, and collects the values after it.

```cpp
    size_t lineEnd = inputData.find('\n', lineBegin);
    if (lineEnd == std::string::npos) {
      lineEnd = inputData.size();
    }
    size_t scanPos = lineBegin;
    long long headerValue = 0;
    if (nextInteger(inputData, scanPos, lineEnd, headerValue)) {
      if (headerValue == 0) {
        reachedEnd = true;
      } else {
        sequenceValues.clear();
        long long currentValue = 0;
        while (nextInteger(inputData, scanPos, lineEnd, currentValue)) {
          sequenceValues.push_back(currentValue);
        }
```

**Gap checker.** `isJollySequence` marks each gap once and rejects anything outside `1 .. valueCount - 1`.

```cpp
  int distinctCount = 0;
  for (size_t idx = 0; idx + 1 < valueCount; idx++) {
    long long cur = values[idx + 1];
    long long prev = values[idx];
    unsigned long long diff = cur >= prev
        ? static_cast<unsigned long long>(cur) - static_cast<unsigned long long>(prev)
        : static_cast<unsigned long long>(prev) - static_cast<unsigned long long>(cur);
    if (diff == 0 || diff >= static_cast<unsigned long long>(valueCount) ||
        seenDifferences[static_cast<size_t>(diff)] != 0) {
      return false;
    }
    seenDifferences[static_cast<size_t>(diff)] = 1;
    distinctCount++;
  }
  return distinctCount == static_cast<int>(valueCount) - 1;
```

## Complexity

| metric | cost |
|---|---|
| time | `O(N)` over all values in the input |
| space | `O(max m)` for the longest line |

The total time is linear in the number of values read, and memory is bounded by the longest single line. Sorting the gaps per line would add a `log m` factor for no gain.

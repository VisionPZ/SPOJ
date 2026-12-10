# G11184 — Jolly Grado 11 (SPOJ)

<https://www.spoj.com/problems/G11184/>

A case is a count followed by that many integers. The gaps between neighbors must be exactly the distances `1` through one less than the count, each used once. Print one verdict per case.

## Problem

Read the input as a stream of integers. Each case starts with a count `caseLength` and continues with the next `caseLength` integers. A count of `0` ends the input. Print `Jolly` when the absolute gaps between neighboring values are exactly the values `1` through `caseLength - 1`, and print `Not jolly` otherwise. A case with one value has no gaps and is `Jolly`.

Reading tokens instead of lines matters. The count states how many integers belong to the case, so a case may sit on one line or span several lines, and two cases may share a line.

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

The first case has gaps `3, 2, 1`. The second case has gaps `3, 2, 3, 7`, so it repeats `3` and misses `1`.

## Idea

Keep a checklist numbered from `1` to `caseLength - 1`, like a teacher ticking attendance numbers on a class list. Walk the values once and tick the gap size between each neighbor. A gap of `0`, a gap at or past `caseLength`, or a gap that is already ticked fails the case at once.

The checklist is a table of stamps. Entry `gapStamp[gap]` holds the number of the last case that used gap size `gap`, and `currentStamp` grows by one per case. A tick from the current case is a hit; an older number is a free slot. No clearing loop is needed between cases.

The gap itself is computed without signed overflow. The program compares the two values as signed numbers, then subtracts their unsigned bit patterns, so a pair such as `-9223372036854775808` and `9223372036854775807` yields the true gap `18446744073709551615` instead of wrapping.

The input arrives as one byte block, and output is collected in a buffer and written in blocks, so the cost per value stays small.

## Why It Works

1. A case with `caseLength` values has `caseLength - 1` gaps. The verdict is `Jolly` exactly when those gaps are the distinct values `1 .. caseLength - 1`.
2. A gap of `0` or a gap at least `caseLength` cannot belong to that set, so the case fails as soon as one appears.
3. A repeated gap leaves another required value missing, so a second tick of the same size fails the case.
4. Every tick carries the current stamp, so a mark made by an earlier case can never pass for a mark of the present case.
5. The count decides how many integers are consumed, which keeps cases aligned when a case spans several lines or shares a line with its neighbor.

Key identifiers in the program:

| term | meaning |
|---|---|
| `readNextInteger` | reads one signed integer from the byte block |
| `scanPosition` | position of the next unread byte |
| `headerValue` | the count that opens a case, or `0` at the end |
| `caseLength` | number of values in the current case |
| `sequenceValues` | values of the current case |
| `absoluteGap` | unsigned size of one neighbor difference |
| `gapStamp` | stamp table indexed by gap size |
| `currentStamp` | stamp of the case being checked |
| `jolly` | verdict of the current case |

Worked trace, printed by the generator from four inputs:

| input tokens | values | gaps | verdict |
|---|---|---|---|
| `4 1 4 2 3` | `1, 4, 2, 3` | `3, 2, 1` | `Jolly` |
| `5 1 4 2 -1 6` | `1, 4, 2, -1, 6` | `3, 2, 3, 7` | `Not jolly` |
| `3 5` then `7 6` | `5, 7, 6` | `2, 1` | `Jolly` |
| `4 1 4` then `2 2` | `1, 4, 2, 2` | `3, 2, 0` | `Not jolly` |

The third row is the shape that a line reader gets wrong. The count `3` is followed by two values on its line and one more on the next line, and the three gaps `2, 1` fill the list for a case of three values.

## Code

**Reader.** A case is accepted only after all `caseLength` values arrive; a short tail at end of input is dropped.

```cpp
    if (headerValue <= 0) {
      break;
    }
    int caseLength = static_cast<int>(headerValue);
    if (static_cast<int>(sequenceValues.size()) < caseLength) {
      sequenceValues.resize(caseLength);
    }
    bool complete = true;
    for (int valueIndex = 0; valueIndex < caseLength; valueIndex++) {
      if (!readNextInteger(inputData, inputLength, scanPosition,
                           sequenceValues[valueIndex])) {
        complete = false;
        break;
      }
    }
    if (!complete) {
      break;
    }
```

**Gap check.** Each gap is marked once with the stamp of the current case, and any gap outside `1 .. caseLength - 1` fails the case.

```cpp
    bool jolly = true;
    if (caseLength > 1) {
      if (static_cast<int>(gapStamp.size()) < caseLength) {
        gapStamp.resize(caseLength, 0);
      }
      currentStamp++;
      for (int pairIndex = 0; pairIndex + 1 < caseLength; pairIndex++) {
        unsigned long long gap = absoluteGap(sequenceValues[pairIndex],
                                             sequenceValues[pairIndex + 1]);
        if (gap == 0 || gap >= static_cast<unsigned long long>(caseLength) ||
            gapStamp[static_cast<size_t>(gap)] == currentStamp) {
          jolly = false;
          break;
        }
        gapStamp[static_cast<size_t>(gap)] = currentStamp;
      }
    }
```

**Gap size.** A signed comparison chooses the larger operand, then the unsigned subtraction gives the exact distance for the full 64-bit range.

```cpp
static unsigned long long absoluteGap(long long firstValue,
                                      long long secondValue) {
  if (firstValue >= secondValue) {
    return static_cast<unsigned long long>(firstValue) -
           static_cast<unsigned long long>(secondValue);
  }
  return static_cast<unsigned long long>(secondValue) -
         static_cast<unsigned long long>(firstValue);
}
```

## Complexity

| metric | cost |
|---|---|
| time | `O(V)` for `V` values in the input |
| space | `O(caseLength)` for the largest case |

Each value enters one read and one gap comparison, and each case costs one stamp increment. Memory is three linear arrays: the input bytes, the values of the current case, and the stamp table. Sorting the gaps per case would cost `O(caseLength log caseLength)` for no gain.

# PKPLOL - 7-Segment Display (SPOJ)

<https://www.spoj.com/problems/PKPLOL/>

## Problem

A 7-segment display shows a digit by lighting some of its seven LEDs, named a through g. Given a digit from 0 to 9, list the lit LEDs in alphabetical order. The input gives T followed by T digits, and each answer is prefixed with its case number.

Input: the first integer is T, then T integers N. Output: one line `Case i: <letters>` per case, letters sorted lexicographically.

| item | bound |
|---|---|
| cases T | up to 1000 |
| digit N | 0 to 9 |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 bytes |

Sample:

```
3
1
2
3
```

Output:

```
Case 1: bc
Case 2: abdeg
Case 3: abcdg
```

## Idea

Each digit always lights the same fixed set of segments, so the problem is a ten-entry lookup, not a computation. Store one string per digit with the letters already in alphabetical order, then print it. Think of a printed checklist: the digit picks the checklist, and every checklist is written in dictionary order from the start.

The algorithm is one table lookup per case, so the cost is O(1) per digit plus the output. The naive alternative stores the segments in drawing order (for example `afedcg` for 6) and needs a sort per case; pre-sorting the table removes that work.

Takeaway: sorting the table once removes every per-case sort.

## Why It Works

1. Which LEDs of a 7-segment display are lit depends only on the digit, so a table indexed by digit is exact.
2. Every table entry is written in alphabetical order, which is exactly the lexicographic order the statement asks for.
3. `scanf` skips any whitespace, so spaces, tabs, blank lines, CRLF and a missing final newline all parse the same way.
4. The case counter runs from 1 to T in input order, matching the required `Case i:` numbering.

| term | meaning |
|---|---|
| `segmentList[digit]` | lit segments of that digit, sorted |
| `caseIndex` | 1-based case number |

Worked example for the sample:

| case | digit | table entry | printed line |
|---|---|---|---|
| 1 | 1 | bc | Case 1: bc |
| 2 | 2 | abdeg | Case 2: abdeg |
| 3 | 3 | abcdg | Case 3: abcdg |

## Code

The table holds each digit's lit segments in alphabetical order:

```cpp
static const char *const segmentList[10] = {
    "abcdef", "bc", "abdeg", "abcdg", "bcfg",
    "acdfg", "acdefg", "abc", "abcdefg", "abcdfg"};
```

Each case reads one digit and prints its entry:

```cpp
    std::printf("Case %d: %s\n", caseIndex, segmentList[digit]);
```

Both `scanf` calls are checked, so a truncated input ends the program cleanly instead of printing garbage.

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) lookup, O(7) output | O(1) |
| all T cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |

The naive form, sorting the lit letters per case, adds O(7 log 7) per case; the sorted table removes it.

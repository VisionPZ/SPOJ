# BWB - Black and White beads (SPOJ)

<https://www.spoj.com/problems/BWB/>

## Problem

Build a bead string of N beads, each white or black. The first bead must be white, and no K black beads may sit in a row. Count the valid strings modulo 1000000007.

The input starts with T, then T lines each hold N and K. Print one answer per line.

| item | bound |
|---|---|
| cases T | up to 1000000 |
| N | 1 to 10000 |
| K | 1 to 100 |

Judge limits: 1 s, 1536 MB, source limit 50000 B.

Sample:

```
3
2 3
2 1
3 4
```

Output:

```
2
1
4
```

## Idea

The first bead is forced white, so the real choice lives in the last N-1 beads: any binary string with no run of K blacks. Counting those strings for every length and every K once, then answering each query with a table lookup, turns a million queries into a million reads.

Let f(m) be the number of length-m binary strings with no K consecutive black beads. The answer for a query is f(N-1).

The naive route recomputes the count per query, which costs O(T·N·K). The precomputed table does the same work once and then answers in constant time.

## Why It Works

1. A valid bead string is a white bead followed by a binary string with no K consecutive blacks.
2. f(0) = 1, the empty string.
3. For m < K no run can reach K, so f(m) = 2^m.
4. For m ≥ K, split the strings by the length of the final black run. Summing the K cases gives f(m) = f(m-1) + f(m-2) + ... + f(m-K).
5. A prefix-sum window returns that sum in O(1) per length, so one K costs O(N).
6. Building every K from 1 to 100 costs O(100·N) once, then answer(N, K) = table[K][N-1].

| term | meaning |
|---|---|
| f(m) | valid strings of m free beads |
| K | the forbidden black run length |
| table[K][m] | f(m) precomputed for that K |

Worked example: N = 3, K = 4 leaves two free beads. No run of 4 is possible, so all 4 strings count. N = 2, K = 3 leaves one free bead, giving WW and WB, so 2.

## Code

Build one row per K with a sliding prefix sum:

```cpp
      if (length < blackLimit) {
        value = powersOfTwo[length];
      } else {
        value = prefixSums[length] - prefixSums[length - blackLimit];
        if (value < 0) value += MOD;
      }
```

Answer each query by a direct table lookup:

```cpp
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int beadCount = input.nextInt();
    int blackLimit = input.nextInt();
    if (beadCount < 1 || blackLimit < 1) break;
    writeAnswer(answerTable[blackLimit][beadCount - 1]);
  }
```

Write digits into a block buffer instead of flushing per line:

```cpp
  while (digitCount > 0) {
    if (outputLength == BLOCK) flushOutput();
    outputBuffer[outputLength++] = digits[--digitCount];
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute table | O(100·N) | O(100·N) |
| one query | O(1) | O(1) |
| whole input | O(T) | O(1) extra |

Big O: O(100·N + T) time and O(100·N) space, with N = 10000 and T up to 1000000. The per-query form is O(T·N·K) time, which the table removes.

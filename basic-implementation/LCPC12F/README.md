# LCPC12F - Johnny The Gambler (SPOJ)

<https://www.spoj.com/problems/LCPC12F/>

## Problem

Johnny is dealt N cards, each showing a number, and must count the index pairs (j, k) with j < k whose two numbers add up to X.

Input: T test cases. Each case gives X, then N, then the N card values. Output: T lines, each `k. S` with the 1-based case number and the pair count.

| item | bound |
|---|---|
| T | not bounded in the statement |
| X | 0 to 2000 |
| N | 1 to 100000 |
| C[i] | 0 to 1000 in the statement |
| judge time | 1 s |
| judge memory | 1536 MB |
| source limit | 50000 B |

Sample:

```
1
10 3 1 5 9
```

Output:

```
1. 1
```

## Idea

Walk the cards left to right while keeping a tally of the values already seen. When card c arrives, every earlier card worth X - c completes a pair with it, so the tally at X - c is added to the answer, and then c is recorded. Each card costs one lookup and one update, so a case costs O(N) instead of the O(N²) of testing every pair.

## Why It Works

1. A pair (j, k) is counted exactly when the later card k is read, because the earlier card j is already in the tally.
2. Each pair has one later card, so no pair is counted twice.
3. A complement outside 0 to 2000 matches no card, so the range guard drops only impossible pairs.
4. The largest answer is N(N-1)/2 = 4,999,950,000 for N = 100000, which exceeds 2³², so the accumulator is 64-bit.

| term | meaning |
|---|---|
| `seenCount[v]` | cards equal to v read so far |
| `complement` | X - c, the value that completes a pair with c |
| `pairCount` | pairs found in the current case |

Worked example with X = 10 and cards 1, 5, 9:

| card | complement | pairs added | tally after |
|---|---|---|---|
| 1 | 9 | 0 | 1:1 |
| 5 | 5 | 0 | 1:1, 5:1 |
| 9 | 1 | 1 | 1:1, 5:1, 9:1 |

The guard keeps the tally index inside the array:

```cpp
      int complement = target - card;
      if (complement >= 0 && complement <= 2000) pairCount += seenCount[complement];
      if (card >= 0 && card <= 2000) seenCount[card]++;
```

## Code

The tally is a fixed array of 64-bit counters, cleared per case.

```cpp
  long long seenCount[2001];
```

For each card, count the earlier cards that complete the pair, then record this card.

```cpp
      int complement = target - card;
      if (complement >= 0 && complement <= 2000) pairCount += seenCount[complement];
      if (card >= 0 && card <= 2000) seenCount[card]++;
```

One output line per case, with the pair count printed as a 64-bit number.

```cpp
    std::printf("%d. %lld\n", caseIndex, pairCount);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + 2001) | O(1) |
| whole input | O(sum of N + 2001·T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cards |
| space | O(1), a fixed 2001-slot tally |

Checking every pair would cost O(N²) per case; the tally makes it one pass.

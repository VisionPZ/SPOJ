# REPEATS — Repeats (SPOJ)

<https://www.spoj.com/problems/REPEATS>

## Problem

Given a binary string of 'a' and 'b' characters (length n ≤ 50000), across up to 20 test cases, find the largest k such that some substring consists of a seed string t repeated k times. Output only k per test case.

**Input:** H, then for each case: n, then n lines each containing one character.  
**Output:** one integer k per test case.

| Constraint | Value |
|---|---|
| n | 1 .. 50000 |
| H | 1 .. 20 |
| Alphabet | {'a', 'b'} |
| Time limit | 2000 ms |
| Source limit | 50000 B |

### Sample

```
Input:
1
17
b
a
b
b
a
b
a
a
b
a
a
b
a
a
b
a
b

Output:
4
```

## Idea

A repeated substring is a block pattern: the seed t repeats side by side. The trick is to check each possible seed length L and use a suffix array + LCP query to jump between block boundaries instead of scanning character by character.

For each period L, place a pointer at every L-th position (0, L, 2L, ...). At each pointer i, compute the longest common prefix between suffixes i and i+L. That match tells how many additional seeds follow the one starting at i: k = LCP(i, i+L) / L + 1. If the match leaves a remainder (LCP mod L ≠ 0), try shifting the start left by (L − remainder) to catch a repeat that starts one boundary earlier. The RMQ sparse table over the LCP array answers every LCP query in O(1). The outer loop runs O(n/1 + n/2 + n/3 + ...) = O(n log n) positions, and each query is O(1), so the total cost is O(n log n).

Without this trick, each candidate substring would need to test its period character by character, costing O(n³) for the whole string.

## Why It Works

1. **Suffix array orders all suffixes lexicographically.** The LCP array stores the length of the longest common prefix between suffix[i] and the suffix just before it in the sorted order. Any two suffixes' common prefix length is the minimum of the LCP values between them — a range minimum query on the LCP array.

2. **A repeated substring with period L aligns two suffixes at distance L.** If the seed t of length L repeats k times starting at position p, then suffix[p] and suffix[p + L] share a common prefix of at least (k − 1) × L characters. LCP(p, p+L) / L + 1 gives k.

3. **Shifting left recovers a repeat that straddles a block boundary.** When LCP(p, p+L) is not a multiple of L, the repeat may start L − (LCP mod L) characters earlier. Checking LCP at that shifted position recovers one more repeat whenever the match there reaches the remainder.

4. **RMQ via a sparse table answers range minima in O(1).** Building the table costs O(n log n) and each query O(1), so the main loop runs in O(n log n) time.

| Symbol | Meaning |
|---|---|
| n | String length |
| L | Candidate seed (period) length |
| i | Start of check (block boundary) |
| LCP(i, j) | Longest common prefix length of suffixes i and j |
| k | Number of repeats of seed t |

**Worked example** (n=17, seed length L=3, repeat at position 4 of 4 seeds "aba"):

```
String: b a b b a b a a b a a b a a b a b
Index:  0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6
                        1 1 1 1 1 1 1
```

Check i=4 with L=3:  
LCP(4, 7) compares suffix[4]="abaabaabaabab" with suffix[7]="aabaabab".  
Match: "abaabaab" = 9 chars.  
k = 9 / 3 + 1 = 4.

No other position gives k > 4, so answer is 4.

## Code

```cpp
struct SuffixData {
  int index, rank[2];
};

bool suffixCompare(const SuffixData& a, const SuffixData& b) {
  if (a.rank[0] != b.rank[0]) return a.rank[0] < b.rank[0];
  return a.rank[1] < b.rank[1];
}
```

*Suffix comparator.* Orders by first rank then second rank; used by std::sort in the prefix-doubling loop.

```cpp
  for (int step = 2; step < stringLength; step <<= 1) {
    rankArray[suffixData[0].index] = 0;
    for (int i = 1; i < stringLength; ++i)
      rankArray[suffixData[i].index] = rankArray[suffixData[i - 1].index] +
        (suffixData[i].rank[0] != suffixData[i - 1].rank[0] ||
         suffixData[i].rank[1] != suffixData[i - 1].rank[1]);
    for (int i = 0; i < stringLength; ++i) {
      suffixData[i].rank[0] = rankArray[suffixData[i].index];
      suffixData[i].rank[1] = (suffixData[i].index + step < stringLength)
        ? rankArray[suffixData[i].index + step] : -1;
    }
    sort(suffixData, suffixData + stringLength, suffixCompare);
  }
```

*Prefix-doubling suffix array.* Each iteration doubles the sort key length by adding the rank at offset `step`. After O(log n) passes the suffixes are fully sorted.

```cpp
void buildLCPArray() {
  int matchedLength = 0;
  for (int i = 0; i < stringLength; ++i) {
    if (rankArray[i] == 0) {
      matchedLength = 0;
      continue;
    }
    int prevSuffix = suffixArray[rankArray[i] - 1];
    while (i + matchedLength < stringLength && prevSuffix + matchedLength < stringLength && inputString[i + matchedLength] == inputString[prevSuffix + matchedLength])
      ++matchedLength;
    lcpArray[rankArray[i]] = matchedLength;
    if (matchedLength > 0) --matchedLength;
  }
}
```

*Kasai's LCP construction.* Uses the property that adjacent suffixes in the sorted array share a common prefix that decreases by at most 1 when moving to the next suffix. O(n).

```cpp
  for (int periodLength = 1; periodLength <= stringLength / 2; ++periodLength) {
    for (int blockIndex = 0; blockIndex + periodLength < stringLength; blockIndex += periodLength) {
      int forwardMatch = queryLCP(blockIndex, blockIndex + periodLength);
      int currentRepeats = forwardMatch / periodLength + 1;
      int remainder = forwardMatch % periodLength;
      if (remainder > 0) {
        int leftIndex = blockIndex - (periodLength - remainder);
        if (leftIndex >= 0) {
          int backwardMatch = queryLCP(leftIndex, leftIndex + periodLength);
          if (backwardMatch >= periodLength - remainder)
            ++currentRepeats;
        }
      }
      if (currentRepeats > maxRepeats) maxRepeats = currentRepeats;
    }
  }
```

*Main repeat-finding loop.* Every block boundary i = t × L checks the forward match and optionally shifts left by L − (forwardMatch mod L) to catch the repeat boundary. O(n log n) total because each period L visits n/L positions.

```cpp
int queryLCP(int leftPos, int rightPos) {
  if (leftPos == rightPos) return stringLength - leftPos;
  int leftRank = rankArray[leftPos];
  int rightRank = rankArray[rightPos];
  if (leftRank > rightRank) swap(leftRank, rightRank);
  int rangeLength = rightRank - leftRank;
  int logVal = logTable[rangeLength];
  return min(stTable[logVal][leftRank + 1], stTable[logVal][rightRank - (1 << logVal) + 1]);
}
```

*RMQ query.* Range minimum over the LCP array between the ranks of the two suffixes. O(1) per query via sparse table.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Suffix array | O(n log n) | O(n) |
| LCP array | O(n) | O(n) |
| RMQ sparse table | O(n log n) | O(n log n) |
| Repeat enumeration | O(n log n) | O(1) |
| **Total** | **O(n log n)** | **O(n log n)** |

The naive O(n³) scan of every start, every period, and every match length would TLE at n=50000. O(n log n) with the suffix array + RMQ technique passes under 2 seconds for all test cases combined.
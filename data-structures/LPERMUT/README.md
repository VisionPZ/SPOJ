# LPERMUT — Longest Permutation (SPOJ)

<https://www.spoj.com/problems/LPERMUT>

## Problem

Find the longest contiguous subsegment of an integer array A that, when sorted, gives the sequence 1, 2, ..., k where k is the segment`s length. Each value in the segment appears at most once, and the largest value equals the segment's length.

**Input:** Line 1: n (1 ≤ n ≤ 100000). Line 2: n integers A₁ … Aₙ (1 ≤ Aᵢ ≤ n).

**Output:** A single integer — the length of the longest valid subsegment.

| Constraint | Value |
|---|---|
| n | 1 … 100000 |
| Values | 1 … n |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

### Sample

```
Input:
5
4 1 3 1 2

Output:
3
```

The segment [3, 1, 2] (positions 3–5) is a permutation of 1, 2, 3, so its length is 3.

## Idea

Split the array at each occurrence of the value 1, because every valid segment must contain exactly one 1. For each region between consecutive 1s (including the 1 itself), expand outward from the 1 and try each possible segment length, which equals the maximum value on the shorter side of the 1. Check three things: no duplicate values inside the segment, the segment's maximum value equals the segment's length, and the prefix sum matches k·(k+1)/2. Each region is processed in O(region size) time, making the whole algorithm O(n).

## Why It Works

A valid segment of length k must:

1. **Contain the value 1** — the set 1…k always includes 1.
2. **Contain no duplicate values** — the set 1…k has k distinct elements.
3. **Have max value equal to k** — 1…k contains exactly k as its largest element.
4. **Have sum k·(k+1)/2** — the sum of 1 through k.

When we anchor at a 1 and pick a candidate length from the nearest side`s maximum, property 3 is satisfied by construction. The duplicate check (previous-occurrence table) and the sum check filter out any invalid segment that would fail property 2 or 4. Splitting by consecutive 1s keeps every region independent: a segment that crosses into another region contains two 1s, which is impossible for any valid permutation.

### Worked example

Input: `5 / 4 1 3 1 2`. Positions: 1:4 2:1 3:3 4:1 5:2.

| 1 at pos | Region | Left candidate | Right candidate | Winner |
|----------|--------|----------------|-----------------|--------|
| 2 | [1, 3] | [1,4] out of bounds | None | - |
| 4 | [3, 5] | [3,5] len=3 ✓ | None | len 3 |

Segment [3, 5] = [3, 1, 2], sum = 6 = 3·4/2, max = 3 = length. Answer is 3.

## Code

```cpp
// Fast integer reader — calls getchar_unlocked once per digit
inline int readInt() {
    int val = 0;
    char ch = getchar_unlocked();
    while (ch >= '0' && ch <= '9') {
        val = val * 10 + (ch - '0');
        ch = getchar_unlocked();
    }
    return val;
}
// Called once per occurrence of value 1
void processSegment(int segL, int segR, int onePos) {
    // Build leftMax[i], segPrev[i] = max(a[i..onePos]), max(prevSame[i..onePos])
    for (int i = onePos - 1; i >= segL; i--) ...
    // Build rightMax[i], segPrev[i] = max(a[onePos..i]), max(prevSame[onePos..i])
    for (int i = onePos + 1; i <= segR; i++) ...
    // Left scan: each i is a possible left end
    for (int i = onePos - 1; i >= segL; i--) {
        if (segPrev[i] >= i) continue;               // duplicate in [i, onePos]
        int segmentLen = segMax[i];                   // max on left half = candidate length
        int rightEnd = i + segmentLen - 1;
        if (rightEnd > segR) continue;                // would cross next 1 (duplicate 1)
        if (segPrev[rightEnd] >= i) continue;         // duplicate in [onePos, rightEnd]
        if (segMax[rightEnd] >= segMax[i]) continue;  // right side has bigger max
        long long sumCheck = prefSum[rightEnd] - prefSum[i - 1];
        if (sumCheck != (long long)segmentLen * (segmentLen + 1) / 2) continue;
        answer = segmentLen;                          // valid, update answer
    }
    // Right scan: each i is a possible right end (symmetric)
    for (int i = onePos + 1; i <= segR; i++) ...
}
```

The main loop finds every 1, computes its region bounds from `prevPos` and `nextPos` tables, and calls `processSegment`. It prints the final answer.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Build prev/next occurrence tables | O(n) | O(n) |
| Prefix sums | O(n) | O(n) |
| Per-region scan (each element visited once across all regions) | O(n) | O(n) per region, reused |
| **Total** | **O(n)** | **O(n)** |

The naive approach — checking every subsegment O(n²) — would time out on n = 100000. Splitting by 1s and scanning each region independently keeps the total work linear.
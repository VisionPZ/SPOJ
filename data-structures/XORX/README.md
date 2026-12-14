# XORX - Xor Max (SPOJ)

<https://www.spoj.com/problems/XORX/>

## Problem

Given an array of N integers and a number X, choose a non-empty subarray whose xor P maximizes `P ^ X` and print P, the xor value of that subarray.

| item | bound |
|---|---|
| test cases T | up to 10 |
| N | up to 200000 |
| X | 1 to 2×10⁹ |
| arr[i] | 1 to 2×10⁹ |

Sample:

```
1
3 7
1 2 3
```

Output:

```
0
```

The whole array xors to `1^2^3 = 0`, and `0^7 = 7` is the largest value reachable with X = 7, so the printed subarray xor is 0.

## Idea

The xor of a subarray equals `prefix[i] ^ prefix[j]` for two prefix xors. Keep all prefixes seen so far in a binary trie, 31 bits wide. For each new prefix P, query the trie with `P ^ X`: the stored prefix Q that maximizes `(P ^ X) ^ Q` also maximizes `(P ^ Q) ^ X`, and `P ^ Q` is the subarray xor. Track the best subarray xor found. Querying before inserting the current prefix keeps the subarray non-empty.

## Why It Works

1. Every non-empty subarray is exactly `prefix[j] ^ prefix[i]` with `i < j`, and every such pair is a non-empty subarray.
2. `(P ^ X) ^ Q = (P ^ Q) ^ X`, so maximizing over Q also maximizes the score of the subarray xor.
3. The trie walk decides bits from 30 down to 0; at each bit it takes the opposite branch of the query bit when that branch exists, which makes the xor bit 1 and is lexicographically optimal.
4. Because the trie holds only earlier prefixes, Q is a distinct position from P, so the chosen subarray has length > 0.

| term | meaning |
|---|---|
| `prefix` | xor of the array up to the current position |
| `candidate` | `prefix ^ Q`, the xor of the chosen subarray |
| `score` | `candidate ^ x`, the value being maximized |

## Code

```cpp
int bestMatch(int value) {
  int node = 0;
  int result = 0;
  for (int bit = 30; bit >= 0; --bit) {
    int branch = (value >> bit) & 1;
    int chosen = branch ^ 1;
    int next = child[node][chosen];
    if (next == 0) {
      chosen = branch;
      next = child[node][chosen];
    }
    result = (result << 1) | chosen;
    node = next;
  }
  return result;
}
```

```cpp
    for (int index = 0; index < elementCount; ++index) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      prefix ^= value;
      int candidate = prefix ^ bestMatch(prefix ^ x);
      int score = candidate ^ x;
      if (score > bestScore) {
        bestScore = score;
        bestSubarray = candidate;
      }
      insertValue(prefix);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N · 31) | O(N · 31) trie nodes |

| measure | Big O |
|---|---|
| time | O(N) with a 31-bit constant |
| space | O(N) with a 31-bit constant |

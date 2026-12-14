# STRLCP - Longest Common Prefix (SPOJ)

<https://www.spoj.com/problems/STRLCP/>

## Problem

A string S supports three operations: `Q i j` prints the longest common prefix of the suffixes S[i..] and S[j..], `R i char` replaces the i-th character, and `I i char` inserts a character after the i-th one. Up to T test cases, |S| up to 100000 and Q up to 150000 per case.

| item | bound |
|---|---|
| test cases T | as given |
| initial length L | 1 to 100000 |
| operations Q | 1 to 150000 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
1
madamimadam
7
Q 1 7
Q 4 8
Q 10 11
R 3 a
Q 1 7
I 10 a
Q 2 11
```

Output:

```
5
1
0
2
1
```

## Idea

The current string is kept in an implicit treap whose in-order walk is exactly S. Every node stores its subtree size and the polynomial hash of its subtree segment modulo 2^61-1. Splitting and merging at a position implements both `R` and `I`.

A prefix hash is read by descending the treap: skip the left subtree, fold its hash in, consume the node character, continue right. Two prefix hashes give the hash of any substring, so the LCP is the largest L such that the first L characters at i and j hash equal; a short gallop followed by a binary search finds it.

## Why It Works

1. In-order position k of the treap is the k-th character of S, so split/merge at k edits exactly the statement's positions.
2. `pull` computes H(segment) = H(left) * B^|right|+1 + ch * B^|right| + H(right), the polynomial hash of the concatenated segment.
3. `prefixHash(k)` accumulates the same formula while walking the search path, so it returns H(S[1..k]) in O(height).
4. H(S[l..r]) = P(r) - P(l-1) * B^(r-l+1); equal hashes of two prefixes of length L mean the first L characters agree, and the predicate is monotone in L, so galloping and binary search return exactly the LCP.
5. Hash equality can only fail by a collision, bounded by the 2^61-1 modulus.

| term | meaning |
|---|---|
| `nodes[t].hash` | polynomial hash of the subtree segment |
| `nodes[t].size` | length of the subtree segment |
| `prefixHash(k)` | hash of the first k characters |

## Code

```cpp
static inline void pull(int t) {
  int l = nodes[t].left;
  int r = nodes[t].right;
  int rs = nodeSize(r);
  nodes[t].size = nodeSize(l) + rs + 1;
  uint64_t value = mulMod(nodeHash(l), powb[rs + 1]);
  value = addMod(value, mulMod(nodes[t].ch, powb[rs]));
  nodes[t].hash = addMod(value, nodeHash(r));
}
```

```cpp
static uint64_t prefixHash(int k) {
  uint64_t acc = 0;
  int t = rootNode;
  while (k > 0 && t) {
    int l = nodes[t].left;
    int ls = nodeSize(l);
    if (k <= ls) {
      t = l;
    } else {
      acc = addMod(mulMod(acc, powb[ls]), nodeHash(l));
      acc = addMod(mulMod(acc, BASE), nodes[t].ch);
      k -= ls + 1;
      t = nodes[t].right;
    }
  }
  return acc;
}
```

```cpp
static int lcpQuery(int i, int j) {
  int lenI = totalLen - i + 1;
  int lenJ = totalLen - j + 1;
  int maxLen = lenI < lenJ ? lenI : lenJ;
  if (i == j) return maxLen;
  uint64_t pi = prefixHash(i - 1);
  uint64_t pj = prefixHash(j - 1);
  if (equalPrefix(i, j, maxLen, pi, pj)) return maxLen;
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(L log L) | O(L) |
| R / I | O(log n) expected | O(1) extra |
| Q | O(log^2 n) expected | O(1) extra |

| measure | Big O |
|---|---|
| time | O((L + Q) log^2 (L + Q)) |
| space | O(L + inserts) |

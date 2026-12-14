# KOSARE - KOSARE (SPOJ)

<https://www.spoj.com/problems/KOSARE/>

## Problem

Mirko owns N boxes, and there are M kinds of toys in total. Box i contains Ki distinct toys. He keeps some of the boxes and throws the rest away. Count the ways to keep boxes so that at least one toy of every kind is present, modulo 1 000 000 007.

| item | bound |
|---|---|
| boxes N | up to 1 000 000 |
| toy kinds M | up to 20 |
| toys per box Ki | 0 to M |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
3 3
3 1 2 3
3 1 2 3
3 1 2 3
```

Output:

```
7
```

## Idea

Encode each box by the bitmask of the toys it contains and count how many boxes have each exact mask. A subset zeta transform (SOS DP) then turns those counts into `count[mask]`, the number of boxes whose mask is contained in `mask`.

A selection made only of boxes contained in `mask` has union inside `mask`, and any of its 2^count[mask] subsets is allowed. Inclusion-exclusion over which toys are still missing converts these "union inside mask" counts into the number of selections whose union is all M toys.

## Why It Works

1. Every selection has a union, and the selections counted by 2^count[mask] are precisely those with union ⊆ mask.
2. Each selection with union U is counted with sign (-1)^(M-|mask|) for every mask ⊇ U, and Σ over those masks is (1-1)^(M-|U|), which vanishes unless U is the full mask.
3. The empty selection has union ∅ and cancels out for M ≥ 1, so the formula counts exactly the non-empty covering selections.
4. The zeta transform computes count[mask] as a sum over submasks in O(M 2^M) additions, and the powers of two are precomputed once.

## Code

```cpp
  for (int b = 0; b < m; b++) {
    int step = 1 << b;
    for (int base = 0; base < size; base += step << 1) {
      for (int i = base; i < base + step; i++) {
        count[i + step] += count[i];
      }
    }
  }
```

```cpp
  for (int mask = 0; mask < size; mask++) {
    int term = power[count[mask]];
    if ((m - __builtin_popcount(mask)) & 1) {
      answer -= term;
    } else {
      answer += term;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| reading and masking boxes | O(total input) | O(2^M) |
| subset zeta transform | O(M 2^M) | O(2^M) |
| powers of two | O(N) | O(N) |
| inclusion-exclusion sum | O(2^M) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + M 2^M) |
| space | O(N + 2^M) |

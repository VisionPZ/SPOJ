# FLWRS — Flowers (SPOJ)

<https://www.spoj.com/problems/FLWRS/>

## Problem

N flower pots stand in a line, each with a unique flower. Reorder them so that no two pots that were neighbours in the original line stay next to each other, and count the valid orders modulo M.

Each judge file holds one test: N on the first line, M on the second. Print a single integer between 0 and M-1.

| item | bound |
|---|---|
| N | 1 to 2000 |
| M | 2 to 1000000000 |
| judge time | 1 s |
| source limit | 50000 B |

The quadratic DP below is what keeps N = 2000 fast; the judge limit is the only timing constraint.

Sample:

```
5
11
```

Output:

```
3
```

## Idea

Think of the N-1 neighbour pairs of the original line as bonds that can be glued. A permutation is bad when it keeps at least one bond together, so count good ones by inclusion-exclusion over the set of glued bonds.

If k bonds are glued, the pots merge into N-k objects: the glued runs plus the untouched pots. A set with c runs has 2 internal orders per run (a run is a chain, so forward or backward), and the N-k objects arrange in (N-k)! ways. Hence a set S contributes 2^c (N-k)! and the answer is the alternating sum over all S.

The naive count walks N! permutations, hopeless at N = 2000. The DP instead tracks S_k, the total of 2^c over sets of k bonds: the last bond either was not chosen (a new run costs a factor 2) or was chosen (the run extends at no cost).

## Why It Works

1. Gluing a set S of k bonds turns the line into N-k blocks, because each bond joins two pots.
2. A block is a path of consecutive pots that must appear contiguously, and a path has exactly 2 linear orders, forward or reverse; a set with c runs gives 2^c orders.
3. The N-k blocks are distinct objects, so they arrange in (N-k)! orders.
4. Inclusion-exclusion with sign (-1)^|S| removes every permutation that keeps at least one bond, leaving exactly the wanted orders.
5. The DP builds S_k one bond at a time: after an unchosen bond a chosen one opens a run (factor 2), after a chosen bond it extends the run (factor 1).

| term | meaning |
|---|---|
| `bondCount` | N-1 neighbour bonds |
| `endFree[k]` | weight of sets of k bonds whose last bond is unchosen |
| `endTaken[k]` | weight of sets of k bonds whose last bond is chosen |
| `ways` | S_k = `endFree[k]` + `endTaken[k]` |
| `factorial[N-k]` | arrangements of the N-k blocks |

For N = 5 the DP gives S = 1, 8, 18, 12, 2:

| k | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| S_k | 1 | 8 | 18 | 12 | 2 |
| (5-k)! | 120 | 24 | 6 | 2 | 1 |
| signed term | +120 | -192 | +108 | -24 | +2 |

The terms sum to 14, and 14 mod 11 = 3, the sample answer.

## Code

**Bond DP.** A chosen bond extends a run, an unchosen one lets the next chosen bond open a new run weighted 2.

```cpp
      for (int chosen = bond; chosen >= 0; chosen--) {
        endTaken[chosen + 1] = (2 * endFree[chosen] + endTaken[chosen]) % modulus;
        endFree[chosen] = (endFree[chosen] + endTaken[chosen]) % modulus;
      }
```

**Inclusion-exclusion sum.** Alternate the sign over the number of glued bonds and weight by the block arrangements.

```cpp
      long long ways = (endFree[chosen] + endTaken[chosen]) % modulus;
      long long term = ways * factorial[potCount - chosen] % modulus;
      if (chosen % 2 == 0) {
        answer = (answer + term) % modulus;
      } else {
        answer = (answer - term + modulus) % modulus;
      }
```

The descending index updates both arrays in place; `endTaken[chosen]` is still the old value when read.

## Complexity

| phase | time | space |
|---|---|---|
| factorial table | O(N) | O(N) |
| bond DP | O(N^2) | O(N) |
| inclusion-exclusion sum | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N^2) per test |
| space | O(N) |

The naive permutation walk is O(N!) time, so the quadratic DP is the difference between a second and an impossible run.

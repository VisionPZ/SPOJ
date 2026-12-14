# MBALL - Mouseball (SPOJ)

<https://www.spoj.com/problems/MBALL/>

## Problem

A football-like game scores in plays worth 2 (safety), 3 (field goal), 6 (touchdown with a failed try), 7 (touchdown plus extra point) and 8 (touchdown plus two-point conversion). For a final score S, count the distinct combinations of plays that add up to S. The order of plays does not matter, so 3 then 6 is the same combination as 6 then 3.

The input starts with N, the number of test cases, then N lines each holding one score S. For every case, print one line with the number of ways to reach that score.

| item | bound |
|---|---|
| cases N | at most 100 |
| score S | 0 to 100000 |

Sample:

```
2
10
6
```

Output:

```
5
3
```

## Idea

Think of making change for a sum with coins of 2, 3, 6, 7 and 8, where paying 2 then 3 is the same as paying 3 then 2. Process one coin value at a time and let `ways[s]` be the number of combinations that sum to s using only the values seen so far. For each value p, sweep s upward and add `ways[s - p]`. Sweeping upward lets one play be reused, and finishing a value before starting the next stops the same combination from being counted in several orders. A direct recursion over all plays would recount every ordering, which is exponentially more work.

## Why It Works

1. Before any play is processed, `ways[0]` is 1 (the empty combination) and every other entry is 0.
2. After processing play p, every combination is either one that avoids p, or one that uses at least one p and is a smaller combination from the same table. The upward sweep `ways[s] += ways[s - p]` applies exactly that split.
3. A combination is fixed by how many of each play it uses, and it is counted at the moment the last of those play values is processed. So every combination is counted once, and no other combination is counted.
4. The largest answer is 2067873883117196 at S = 100000, which fits in a signed 64-bit integer (below 2^63).

The statement's own example shows the five ways to score 10: five safeties; two field goals and two safeties; touchdown plus extra point plus field goal; touchdown plus two-point conversion plus safety; touchdown with a failed try plus two safeties.

| term | meaning |
|---|---|
| `ways` | combinations per score |
| `plays` | the five score values 2, 3, 6, 7, 8 |

## Code

```cpp
  const int plays[5] = {2, 3, 6, 7, 8};
  for (int playIndex = 0; playIndex < 5; playIndex++) {
    const int play = plays[playIndex];
    for (int score = play; score <= maxScore; score++) {
      ways[score] += ways[score - play];
    }
  }
```

```cpp
    if (std::scanf("%d", &score) != 1) return 0;
    std::printf("%lld\n", ways[score]);
```

The first block builds the whole table once, before reading any case. The second block answers each case with one lookup.

## Complexity

| phase | time | space |
|---|---|---|
| table build | O(5 * 100000) | O(100000) |
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(maxScore * 5 + N) |
| space | O(maxScore) |

A per-case recursion over orderings would cost exponential time; the table replaces it with a fixed precomputation.

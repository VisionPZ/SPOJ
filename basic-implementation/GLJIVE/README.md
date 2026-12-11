# GLJIVE — Jive (SPOJ)

<https://www.spoj.com/problems/GLJIVE/>

## Problem

Ten mushrooms with scores up to 100 are picked in order, possibly not all of them. Maximize the score closest to 100, preferring the greater score on a tie. Input is ten lines; output the score.

| item | bound |
|---|---|
| mushrooms | exactly 10 |
| score each | 1 to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10
20
30
40
50
60
70
80
90
100
```

Output:

```
100
```

## Idea

Because mushrooms are picked in order, every possible score is a prefix sum. Track the running total and keep the prefix closest to 100, replacing it on a tie only when it is larger.

## Why It Works

1. Picking in order means any choice is a prefix, and every prefix is achievable.
2. Prefix sums increase, so comparing each new one with the best so far covers all options.
3. The tie rule prefers the greater value, which is the later prefix.

| term | meaning |
|---|---|
| `total` | running prefix sum |
| `answer` | best prefix so far |

## Code

```cpp
    total += value;
    const int candidateDistance = std::abs(total - 100);
    const int answerDistance = std::abs(answer - 100);
    if (candidateDistance < answerDistance ||
        (candidateDistance == answerDistance && total > answer)) {
      answer = total;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one run | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(1) |
| space | O(1) |

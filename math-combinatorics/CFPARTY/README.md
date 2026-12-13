# CFPARTY - Party (SPOJ)

<https://www.spoj.com/problems/CFPARTY/>

## Problem

n people at a party leave in waves: first those with 0 friends among the people still there, then those with exactly 1 friend among those who stayed, then exactly 2, and so on up to n-1. What is the maximum number of people that can stay at the end?

| item | bound |
|---|---|
| cases t | 1 to 100000 |
| n | 1 to 100000 |
| source limit | 50000 B |

Sample:

```
1
3
```

Output:

```
1
```

## Idea

The answer is `max(0, n-2)`. At most n-2 people can stay, because at least two always leave. The bound is attained by the complete graph on n vertices with one edge deleted: two vertices then have degree n-2 and the rest n-1, so stages 0 to n-3 remove nobody, stage n-2 removes exactly those two, and the remaining clique K(n-2) has degree n-3, below the only later stage n-1. For n=1 the lone person has 0 friends and leaves, so the answer is 0.

## Why It Works

1. At least one person leaves: if nobody ever did, every degree would be at least k at every stage k, so at stage n-1 everyone would have degree n-1, a clique, and everyone leaves at once.
2. One leaver is impossible: let x leave alone at stage j. A survivor not friends with x keeps one degree at every stage, which would equal some stage in 0..n-1, impossible. So x was friends with all n-1 survivors and j = n-1. Each survivor's degree d+1 then avoids every stage 0..n-2, forcing d+1 = n-1, but then it leaves at stage n-1 too.
3. Hence at least two people leave and at most n-2 stay.
4. K(n) minus one edge keeps exactly n-2: the two endpoints leave at stage n-2 and the remaining clique has degree n-3, which no later stage matches.
5. n=1 gives 0 and n=2 gives 0 (an edge or no edge removes both), matching `max(0, n-2)`.

| term | meaning |
|---|---|
| `people` | n, the number of people at the party |
| `testCount` | t, the number of test cases |

## Code

```cpp
  while (testCount--) {
    int people;
    if (std::scanf("%d", &people) != 1) return 0;
```

```cpp
    std::printf("%d\n", people > 2 ? people - 2 : 0);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(t) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of tests |
| space | O(1) |

# BAISED — Biased Standings (SPOJ)

<https://www.spoj.com/problems/BAISED/>

## Problem

N teams each state a preferred place 1..N. Assign every team a distinct place minimizing the sum of absolute differences between preference and place. Print that minimum badness.

| item | bound |
|---|---|
| teams N | up to 100000 |
| input file | at most 5 MB |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2

7
noobz 1
llamas 2
Winn3rz 2
5thwheel 1
NotoricCoders 5
StrangeCase 7
WhoKnows 7

3
ThreeHeadedMonkey 1
MoscowSUx13 1
NeedForSuccess 1
```

Output:

```
5
3
```

## Idea

Sort the preferences and match them to places 1..N in order. The badness is the sum of absolute differences.

## Why It Works

1. For any two teams with preferences `a <= b` assigned places `p > q`, swapping to `a -> q`, `b -> p` never increases the cost (the exchange inequality for absolute values).
2. Repeated exchanges turn any assignment into the sorted one without increasing cost.
3. The sorted matching is therefore optimal, and its cost is computed in one pass.

| term | meaning |
|---|---|
| `preferences` | sorted preferred places |
| `badness` | sum of absolute differences |

## Code

```cpp
    std::sort(preferences.begin(), preferences.end());
    long long badness = 0;
    for (int index = 0; index < teamCount; index++) {
      const long long difference = static_cast<long long>(preferences[index]) - (index + 1);
      badness += difference < 0 ? -difference : difference;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |

# MKBUDGET - Making A Budget (SPOJ)

<https://www.spoj.com/problems/MKBUDGET/>

## Problem

For each case: N months (N ≤ 24), then hire cost, monthly salary and severance pay, then the minimum workers needed each month. Workers may be kept through cheap months instead of being fired and rehired. Terminating everyone after the last month is free. Print the minimum total cost as `Case k, cost = $X`, until a terminating 0.

Sample:

```
3 400 500 600 10 9 11
8 400 600 600 11 9 10 14 9 9 13 15
0
```

Output:

```
Case 1, cost = $19900
Case 2, cost = $66600
```

## Idea

Let `w_i` be the workers employed in month `i`. Month `i` costs `salary * w_i`, plus `hire * max(0, w_i - w_{i-1})`, plus `severance * max(0, w_{i-1} - w_i)`, with `w_0 = 0`. An optimal solution never uses a headcount that is not `0` or some month's requirement: if a whole plateau of `w` sat above every requirement and at a value no month demands, lowering it by one saves salary and never increases the hire/fire total. So DP over the at most 26 distinct values of `need ∪ {0}` suffices.

```cpp
    std::vector<long long> levels(need);
    levels.push_back(0);
    std::sort(levels.begin(), levels.end());
    levels.erase(std::unique(levels.begin(), levels.end()), levels.end());
```

## Why It Works

1. Any feasible schedule is exactly a sequence `w_i ≥ need_i` with `w_0 = 0`, and the cost is the sum of salary, hires on increases and severance on decreases.
2. Take an optimal schedule and a maximal plateau where `w` equals `c > 0` and `c` is no requirement. Its left edge cannot be a hire (a hire above the requirement is waste), so lowering the plateau saves severance on the left and salary everywhere, while the right edge changes by at most one hire (`-hire`) or one severance (`+severance`), never more than what is saved.
3. Repeating this leaves only levels from `need ∪ {0}`; the DP tries every transition between them each month, so it finds the optimum among all schedules.

```cpp
          long long change = 0;
          if (levels[target] > levels[source]) {
            change = hireCost * (levels[target] - levels[source]);
          } else {
            change = severance * (levels[source] - levels[target]);
          }
          const long long candidate = dp[source] + salary * levels[target] + change;
```

## Code

`solution.cpp`: read cases until 0, build the level set, keep `dp[level]` = cheapest cost for each headcount level after the current month, and print the best final state.

```cpp
    std::printf("Case %d, cost = $%lld\n", caseNumber, best);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N * L^2), L ≤ N + 1 ≤ 25 | O(L) |
| whole input | O(total months * L^2) | O(L) |

| measure | Big O |
|---|---|
| time | quadratic in the number of months per case |
| space | linear in the number of distinct requirements |

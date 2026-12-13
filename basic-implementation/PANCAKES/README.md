# PANCAKES - Pancake buffet (SPOJ)

<https://www.spoj.com/problems/PANCAKES/>

## Problem

Several test cases, each listing N bought ingredient quantities and R recipes; a recipe line gives the amounts needed for ten pancakes. For every case print the recipe that yields the most entire pancakes and that amount; ties go to the first recipe. Input ends with `0 0`.

| item | bound |
|---|---|
| ingredients N | 1 to 50 |
| recipes R | 1 to 100 |
| quantities | 0 to 10^6 |
| time limit | 0.200 s |

Sample:

```
3 2
20 20 20
5 10 1
2 1 3

0 0
```

Output:

```
2 66
```

## Idea

A recipe line describes ten pancakes, so one pancake consumes `needed[i] / 10` of ingredient i and k pancakes consume `k * needed[i] / 10`. The largest feasible k for one ingredient is therefore `floor(bought[i] * 10 / needed[i])`, and a recipe is limited by its scarcest ingredient, the minimum over i. An ingredient with requirement zero never limits and is skipped. Keeping a candidate only on a strict improvement makes the earliest recipe win ties.

## Why It Works

1. Making k pancakes requires `ceil(k * needed[i] / 10) <= bought[i]` for every i, which for integer `bought[i]` is the same as `k * needed[i] / 10 <= bought[i]`.
2. That inequality is `k <= floor(bought[i] * 10 / needed[i])`, so the best k for a recipe is the minimum of these bounds.
3. `needed[i] == 0` gives no bound at all, so skipping it is exact.
4. Comparing with `>` instead of `>=` keeps the first recipe when two yields tie.

## Code

```cpp
      for (long long index = 0; index < ingredientCount; index++) {
        long long required = 0;
        if (!nextInt(required)) return 0;
        if (required == 0) continue;
        const long long possible = bought[index] * 10 / required;
        if (limit < 0 || possible < limit) limit = possible;
      }
```

```cpp
      if (limit > bestCount) {
        bestCount = limit;
        bestRecipe = recipe;
      }
```

Input is read through a buffered `fread` scanner that skips all whitespace, so blank lines between test cases and a missing final terminator are handled.

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N * R) | O(N) |
| whole input | O(total numbers read) | O(N) |

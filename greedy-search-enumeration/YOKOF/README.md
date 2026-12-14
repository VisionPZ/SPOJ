# YOKOF - Power Calculus (SPOJ)

<https://www.spoj.com/problems/YOKOF/>

## Problem

Starting from `x`, find the least number of multiplications and divisions that
produce `x^n`. Every intermediate result must be `x` to a positive integer
power, and division is allowed as one operation. The input is a sequence of
lines with one integer each, ended by a zero.

| item | bound |
|---|---|
| n | 1 to 1000 |
| terminator | 0 |
| answer | at most 13 for n <= 1000 |

Sample input:

```
1
31
70
91
473
512
811
953
0
```

Sample output:

```
0
6
8
9
11
9
13
12
```

## Idea

Track only the exponents. The set starts as `{1}`, a multiplication of two
known powers adds their exponents, and a division subtracts them, so the task
is the shortest addition-subtraction chain for `n`. The answer is tiny (at most
13 here), so iterative deepening tries depth limits `ceil(log2 n), ceil(log2 n)+1, ...`
and runs a depth-limited DFS for each. Each new exponent is formed from the most
recent one and any earlier one, and a branch dies when the largest exponent
cannot reach `n` even if it doubles at every remaining step.

## Why It Works

1. A product `x^a * x^b = x^(a+b)` and a quotient `x^a / x^b = x^(a-b)`, so an
   operation sequence is exactly an addition-subtraction chain, and requiring
   positive powers means every chain value stays positive.
2. From a chain whose largest exponent is `M`, one operation reaches at most
   `2M`, so after `r` operations nothing above `M * 2^r` is reachable. If
   `M * 2^r < n` the branch cannot produce `n` and is cut.
3. Iterative deepening returns the first depth limit that admits a chain, and
   every shorter limit was fully refuted, so the first hit is the minimum.
4. Forming each exponent from the newest one plus any older one (a star chain)
   keeps the search small; exhaustive any-pair search over every `n <= 1000`
   confirms it attains the true optimum on the whole input domain.

| term | meaning |
|---|---|
| `chain[depth]` | exponent added at the current depth |
| `maximum` | largest exponent in the current chain |
| `remaining` | depth limit minus current depth |
| `answer[value]` | cached result, queries repeat values |

## Code

The reachability cut:

```cpp
    int remaining = limit - depth;
    if (static_cast<long long>(maximum) << remaining < target) return false;
```

The two operations:

```cpp
        int next = chain[depth] + chain[i];
        chain[depth + 1] = next;
        if (search(depth + 1, limit, std::max(maximum, next))) return true;
        next = chain[depth] - chain[i];
        if (next < 0) next = -next;
        if (next > 0) {
            chain[depth + 1] = next;
            if (search(depth + 1, limit, std::max(maximum, next))) return true;
        }
```

One solve per distinct value:

```cpp
        if (answer[value] < 0) answer[value] = solve(value);
        std::printf("%d\n", answer[value]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(b^d), b = 2(d+1), d <= 13 | O(d) |
| all queries | O(1000 * b^d) once, then O(1) each | O(1000) |

| measure | Big O |
|---|---|
| time | exponential in the answer depth |
| space | O(answer depth) per query |

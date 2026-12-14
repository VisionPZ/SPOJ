# NABILISU

## Problem

Nabil and Muzahid have breakfast and Nabil always has the bigger bill. Muzahid leaves the waiter a tip of at least one taka so that, in the end, both pay the same amount. For each test case with Nabil's bill `a`, Muzahid's bill `b` and the waiter's tip `k`, decide whether the equal-payment condition is possible and print `Case i: YES` or `Case i: NO`.

## Idea

Nabil pays exactly his bill `a`. Muzahid pays his bill plus the tip, `b + k`. The two payments match only when `a == b + k`, and the statement insists that Muzahid tips at least one taka, so `k == 0` is always `NO`. Each test case is therefore one comparison.

## Why It Works

The problem asks whether the two final payments can be equal, and the only amounts involved are the two bills and the tip. Equality `a == b + k` is exactly the condition, and the extra rule "at least 1 taka" removes the `k == 0` case, which is why `50 50 0` is `NO` even though `50 == 50 + 0`. No search or simulation is needed: the predicate is checked directly for every case.

## Code

```cpp
#include <cstdio>

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
```

```cpp
        bool possible = k >= 1 && a == b + k;
        printf("Case %d: %s\n", i, possible ? "YES" : "NO");
```

## Complexity

O(T) time and O(1) extra space.

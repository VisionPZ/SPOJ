# MORENA - Morenas Candy Shop ( Easy ) (SPOJ)

<https://www.spoj.com/problems/MORENA/>

## Problem

Supermarkets stand in a row with heights `A[1..N]`. A path is alternate only when the differences between successive heights strictly alternate between positive and negative, and it must start at supermarket 1 and end at supermarket N. Print the largest number of supermarkets on such a path.

| item | bound |
|---|---|
| N | 1 to 10^6 |
| height | -10^18 to 10^18 |

Sample 1:

```
5
1 2 3 4 5
```

Output:

```
2
```

Sample 2:

```
8
1 4 2 10 1 9 7 8
```

Output:

```
8
```

## Idea

Only the direction of the last step matters, so keep two counters: `up`, the best path length ending with a rise, and `down`, the best length ending with a fall. A rise after a fall extends `down`; a fall after a rise extends `up`. Equal neighbours change nothing.

## Why It Works

1. Equal adjacent heights can never both sit on a strictly alternate path, so skipping them loses nothing.
2. Among paths with the same last direction, the longer one always dominates, so one counter per direction is enough.
3. The best path can always be chosen to start at the first supermarket and end at the last one: a path that ends inside the final monotone run is extended or re-pointed to the last supermarket without losing a step.
4. Both counters start at 1 for the first supermarket, so one left-to-right scan leaves `max(up, down)` as the answer.

## Code

```cpp
        if (current > previous) {
            up = down + 1;
        } else if (current < previous) {
            down = up + 1;
        }
```

```cpp
    std::printf("%lld\n", up > down ? up : down);
```

## Complexity

| phase | time | space |
|---|---|---|
| one scan over N heights | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |

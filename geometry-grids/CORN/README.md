# CORN - Corn Headache (SPOJ)

<https://www.spoj.com/problems/CORN/>

## Problem

Each corn is a cone. A test case gives the base radius `R`, the seed density `S` per square centimetre and the height `H`, written as `ReSeH`. Report the number of seeds on the lateral surface, rounded up to a whole number. `pi` is exactly 3.1415 and `R, S, H < 1000`; the three numbers may be fractional.

| item | bound |
|---|---|
| cases t | several per file |
| R, S, H | below 1000, possibly fractional |
| pi | 3.1415 |
| answer | integer, rounded up |

Sample:

```
1
2e4e20
```

Output:

```
506
```

## Idea

Split each line on the letter `e` to obtain `R`, `S` and `H` as floating point numbers. The cone's lateral area is `pi * R * l` with slant height `l = sqrt(R*R + H*H)`. Multiplying by the seed density `S` and taking the ceiling gives the seed count.

## Why It Works

1. The radius, the height and the slant height of a cone form a right triangle, so `l = sqrt(R*R + H*H)`.
2. Cutting the lateral surface along a generator unfolds it into a circular sector of radius `l` and arc length `2*pi*R`, whose area is `(1/2) * 2*pi*R * l = pi*R*l`.
3. Seeds are uniform at `S` per square centimetre, so the expected count is `pi*R*l*S`.
4. A seed count is a whole number and any leftover fraction means one more seed, so the answer is the ceiling of that product.

| term | meaning |
|---|---|
| `R` | base radius |
| `H` | height |
| `S` | seeds per square centimetre |
| `l` | slant height |

## Code

```cpp
        double lateral = 3.1415 * value[0] * sqrt(value[0] * value[0] + value[2] * value[2]);
        printf("%d\n", (int)ceil(lateral * value[1]));
```

```cpp
            while ((c = getchar()) != EOF &&
                   (c == ' ' || c == '\n' || c == '\r' || c == '\t' || c == 'e' || c == 'E')) {
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole file | O(total input length) | O(1) |

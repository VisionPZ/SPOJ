# NWERC11B - Bird tree (SPOJ)

<https://www.spoj.com/problems/NWERC11B/>

## Problem

The Bird tree is the infinite binary tree `bird = 1/1 : 1/(bird+1) : (1/bird)+1`, which contains every positive rational exactly once. Given a reduced fraction `a/b`, print the string of `L`/`R` directions that locates it from the root.

| item | bound |
|---|---|
| cases T | up to 100 |
| a, b | 1 to 10^9, gcd(a,b)=1 |
| answer length | up to 10000 per case |

Sample:

```
3
1/2
2/5
7/3
```

Output:

```
L
LRR
RLLR
```

## Idea

At a node holding `v`, the left subtree is `1/(x+1)` and the right subtree is `1/x+1`, both taken over the whole tree `x`. So `v < 1` means the fraction sits on the left: invert the map, `x = 1/v - 1`. And `v > 1` means the right: `x = 1/(v-1)`. For `v = a/b` those updates are `(a,b) = (b-a, a)` and `(a,b) = (b, a-b)`; the loop ends at `a = b = 1`.

## Why It Works

1. The left subtree `1/(bird+1)` contains exactly the values below 1, and the right subtree `(1/bird)+1` exactly the values above 1, so each comparison picks the correct side.
2. The maps are invertible: `1/(x+1) = a/b` gives `x = (b-a)/a`, and `1/x+1 = a/b` gives `x = b/(a-b)`.
3. Both updates strictly decrease `a + b`, so the descent terminates; `gcd(a,b) = 1` makes the only fixed point `a = b = 1`.
4. Replaying the emitted directions from `1/1` inverts each step, rebuilding `a/b` exactly, so the string is the unique path.

| term | meaning |
|---|---|
| `a`, `b` | numerator and denominator of the current fraction |
| `length` | bytes buffered before the next `fwrite` |

## Code

```cpp
    while (a != b) {
      if (a > b) {
        buffer[length++] = 'R';
        long long difference = a - b;
        a = b;
        b = difference;
```

```cpp
      } else {
        buffer[length++] = 'L';
        long long difference = b - a;
        b = a;
        a = difference;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(answer length) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the total answer length |
| space | O(1) beyond a fixed 4096-byte buffer |

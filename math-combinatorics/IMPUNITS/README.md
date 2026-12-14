# IMPUNITS - Imperial Units (SPOJ)

<https://www.spoj.com/problems/IMPUNITS/>

## Problem

A measurement system has N units U1..UN, and for each adjacent pair `Ai Ui` is equivalent to `Bi Ui+1` (1 ≤ Ai < Bi ≤ 100). For every test case, print the smallest positive integers C and D with `C U1` equivalent to `D UN`. Cases repeat until a line with -1.

| item | bound |
|---|---|
| units N per case | 2 to 10 |
| Ai, Bi per relation | 1 ≤ Ai < Bi ≤ 100 |
| cases | until a line with -1 |

Sample:

```
5
1 2
2 3
3 4
2 5
2
6 9
-1
```

Output:

```
1 10
2 3
```

## Idea

Chain the relations: `U1 = (B1/A1) U2 = ... = (B1...B(N-1))/(A1...A(N-1)) UN`. So `C U1 = D UN` reduces to `C = PA/g` and `D = PB/g`, where `PA` is the product of all Ai, `PB` the product of all Bi, and `g = gcd(PA, PB)`. Multiply one pair at a time and divide both products by their gcd after each step, which keeps them reduced and small.

## Why It Works

1. Each relation `Ai Ui = Bi Ui+1` is exact, so the whole chain gives `PA U1 = PB UN`.
2. Every integer solution of that equation is a multiple of the reduced fraction `(PA/g, PB/g)`, so the minimal C is `PA/g`.
3. Dividing by the gcd after every multiplication gives the same reduced fraction as dividing once at the end, because gcd extraction is associative over products.
4. With N ≤ 10 and factors ≤ 100, both products stay below `10^18`, which fits in a signed 64-bit integer.

| term | meaning |
|---|---|
| `first` | C, the running product of the Ai |
| `last` | D, the running product of the Bi |
| `common` | gcd of the two running products |

## Code

```cpp
static int64_t gcd64(int64_t a, int64_t b) {
    while (b != 0) {
        int64_t remainder = a % b;
        a = b;
        b = remainder;
    }
    return a;
}
```

```cpp
            first *= left;
            last *= right;
            int64_t common = gcd64(first, last);
            first /= common;
            last /= common;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N log M) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input, with a gcd per relation |
| space | O(1) |

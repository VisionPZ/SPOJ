# NINJA3 - STUNNING GCD (SPOJ)

<https://www.spoj.com/problems/NINJA3/>

## Problem

Given N, a, b, build X by writing N exactly a times and Y by writing N exactly b times, then print gcd(X, Y).

| item | bound |
|---|---|
| cases T | up to 100 |
| N, a, b | 1 to 10^18 |

Sample:

```
1
123 2 3
```

Output:

```
123
```

## Idea

Let d be the digit count of N and B = 10^d. Writing N a times is X = N * R(a), where R(k) = 1 + B + ... + B^(k-1) is the base-B repunit. Hence gcd(X, Y) = N * gcd(R(a), R(b)) = N * R(g), g = gcd(a, b), and N * R(g) is exactly the decimal digits of N repeated g times. Only gcd(a, b) is needed.

## Why It Works

1. Concatenating N a times shifts by d digits per copy, so X = N * (B^(a-1) + ... + B + 1) = N * R(a).
2. R(a) mod R(b) = R(a mod b), so Euclid on the exponents gives gcd(R(a), R(b)) = R(gcd(a, b)).
3. gcd(N * R(a), N * R(b)) = N * gcd(R(a), R(b)) because N divides both numbers.
4. Since N < B, N * R(g) has the digits of N in each of the g base-B blocks, with no carries: N's decimal string repeated g times.
5. The output is streamed through a fixed buffer, so memory does not grow with g.

| term | meaning |
|---|---|
| `g` | gcd(a, b) |
| `digits` | decimal representation of N |
| `copies` | copies of `digits` in one full buffer |

## Code

```cpp
static u64 gcd64(u64 x, u64 y) {
  while (y != 0) {
    u64 r = x % y;
    x = y;
    y = r;
  }
  return x;
}
```

```cpp
    while (used * 2 <= sizeof buffer) {
      std::memcpy(buffer + used, buffer, used);
      used *= 2;
      copies *= 2;
    }
    while (g >= copies) {
      if (std::fwrite(buffer, 1, used, stdout) != used) return 0;
      g -= copies;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| gcd | O(log min(a, b)) | O(1) |
| output | O(digits(N) * g) | O(1) |

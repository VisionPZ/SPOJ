# FAST2 - Ultra fast sum (SPOJ)

<https://www.spoj.com/problems/FAST2/>

## Problem

For each of T queries, output the sum 2^0 + 2^1 + ... + 2^n modulo M = 1298074214633706835075030044377087.

| item | bound |
|---|---|
| cases T | not bounded in the statement |
| n | 0 to 500 |
| modulus M | 34 decimal digits |
| source limit | 500 bytes |

Sample:

```
3
0
1
2
```

Output:

```
1
3
7
```

## Idea

The sum is 2^(n+1) - 1. Because n never exceeds 500, precompute 2^k mod M for k = 0..501 once in 128-bit integers, render each of the 501 answers to text once, and make every query a lookup plus a `puts`.

To fit the 500-byte source limit, the modulus is built as `2^110 - 2^56 - 1` (its exact decimal value is the one in the statement) and each answer string is stored right-aligned in a 35-byte row whose first byte holds the start offset.

## Why It Works

1. The geometric series gives 2^0 + 2^1 + ... + 2^n = 2^(n+1) - 1.
2. M = 2^110 - 2^56 - 1 < 2^110, so every residue and its double fit in `unsigned __int128`, and the reduction is exact.
3. Every answer is below M < 10^34, so it has at most 34 digits and fits in the fixed row; the stored offset points at the first digit and the row is zero-initialized, so `puts` stops at the terminator.
4. Powers are reduced while doubling, so the table entry for n+1 is 2^(n+1) mod M and the answer is `(powers[n + 1] + modulus - 1) % modulus`.

## Code

```cpp
  I v=p[n+1]=p[n]*2%m;
  v=(v+m-1)%m;
```

```cpp
  do s[n][--k]='0'+(int)(v%10); while(v/=10);
```

```cpp
  puts(s[n]+s[n][0]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(501) | O(501) |
| per query | O(1) | O(1) |
| whole run | O(T + 501) | O(501) |

| measure | Big O |
|---|---|
| time | linear in T |
| space | constant |

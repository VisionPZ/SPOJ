# ARCTAN — Use of Function Arctan (SPOJ)

<https://www.spoj.com/problems/ARCTAN/>

## Problem

For each positive integer A, find the smallest B + C over positive integers B and C with

`arctan(1/A) = arctan(1/B) + arctan(1/C)`.

Input is T, then T lines with one A (1 ≤ A ≤ 60000). Output one line per A.

| item | bound |
|---|---|
| queries T | about 1000 |
| A | 1 to 60000 |
| judge limit | 2 s, 1536 MB, 256 B source |

The 256-byte source limit is part of the problem: the whole program must be golfed.

Sample:

```
1
1
```

Output:

```
5
```

## Idea

Apply tan to both sides. With `tan(u + v) = (tan u + tan v) / (1 − tan u tan v)` and `tan(arctan x) = x`, the identity becomes

`1/A = (1/B + 1/C) / (1 − 1/(BC)) = (B + C) / (BC − 1)`,

so `BC − 1 = A(B + C)`, which is `(B − A)(C − A) = A² + 1`. Every divisor d of A² + 1 therefore gives one pair, `B = A + d` and `C = A + (A² + 1)/d`, and the answer is `2A` plus the smallest `d + (A² + 1)/d`.

So the program scans d from 1 to √(A²+1), keeps the divisor pair with the smallest sum, and prints `2A + d + e`. The scan is O(A) per query, which is 6·10^7 steps at the limit.

## Why It Works

1. `tan` is one-to-one on the range of the arctans here, so the tangent identity is equivalent.
2. The tangent addition formula turns the equation into `A(B + C) = BC − 1`.
3. Adding `A²` to both sides factors it as `(B − A)(C − A) = A² + 1`.
4. Positive B and C correspond to positive divisor pairs of A² + 1.
5. `d + n/d` is smallest at the divisor nearest √n, so scanning all divisors up to the square root finds it.

| term | meaning |
|---|---|
| `n` | A² + 1 |
| `x` | the scanned divisor |
| `y`, `u` | the best divisor pair |

A worked trace for A = 1:

| step | value |
|---|---|
| n | 2 |
| divisors | 1 and 2 |
| best sum | 3 |
| answer | 2·1 + 3 = 5 |

## Code

The whole program, 216 bytes, one line after the include:

```cpp
int main(){int T,A;for(scanf("%d",&T);T--;){scanf("%d",&A);long long n=(long long)A*A+1,x=1,y=0,u=0;for(;x*x<=n;x++)if(n%x==0){long long z=n/x;if(!y||x+z<y+u)y=x,u=z;}printf("%lld\n",2LL*A+y+u);}}
```

`n` is A² + 1, `x` walks the divisors, and `y`/`u` remember the best pair seen. `64-bit` arithmetic is needed because A² + 1 reaches 3.6·10^9, past a signed 32-bit range. The single `printf` per query keeps the output short.

## Complexity

| phase | time | space |
|---|---|---|
| one divisor scan | O(A) | O(1) |
| all queries | O(T · A) | O(1) |
| output | O(1) per line | O(1) |

| measure | Big O |
|---|---|
| time | O(T · A) |
| space | O(1) |

Trying every B and C pair would be O(A²) per query, far past the limit.

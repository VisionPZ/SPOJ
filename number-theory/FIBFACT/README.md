# FIBFACT — Fibonacci Factor (SPOJ)

<https://www.spoj.com/problems/FIBFACT/>

## Problem

For an integer n above 2, let F(n) be the nth Fibonacci number. Print the smallest prime P that divides F(n) but divides no earlier Fibonacci number. Print IMPOSSIBLE when no such prime exists.

Input starts with the number of cases T, then T values of n. Output is one answer per case.

| Item | Bound |
|---|---|
| Cases T | 1 to 20 |
| Value n | 3 to 118 |
| Answer P | below 2^64 |
| Judge limit | 3.576 s, 1536 MB, 700 B source |

The 700 B cap is counted on the source with CRLF line endings, not on the file as saved. A source with N bytes and one LF per line costs N plus the line count. This kit's source is 602 bytes over 30 lines, so 632 bytes as the judge counts it, with 68 bytes to spare.

The answer bound fixes n: n = 119 already needs a prime above 2^64, so 118 is the largest legal value.

The sample case:

```
2
3
8
```

```
2
7
```

## Idea

Think of each prime as a name that gets crossed off a list the first time it divides a Fibonacci number. The task asks for the first name whose crossing number is exactly n.

That crossing number is the rank of apparition z(p): the least k with p dividing F(k). The required P is the smallest prime with z(p) = n.

The primes that first appear at n sit in the primitive part of F(n), written Phi(n): F(n) divided by every Phi(d) for a proper divisor d of n. A few primes that divide n itself also land there without having rank n, so we strip them. What remains is factored by a Fermat pre-check plus Pollard rho, and its smallest factor is the answer. Trial division of F(n) instead is hopeless: F(83) is a 17-digit prime.

Takeaway: rank of apparition turns "divides no earlier Fibonacci number" into a clean factor-selection rule.

## Why It Works

1. Every prime p has a rank z(p), the least k with p dividing F(k).
2. p divides F(n) exactly when z(p) divides n.
3. So the answer is the smallest prime whose rank equals n.
4. The primitive part Phi(n) = F(n) / prod(Phi(d) for proper divisors d) collects the primes of rank n.
5. A prime factor of Phi(n) can also have rank n / p^e when p divides n, so primes that divide n are removed.
6. n = 5 is the one exception: P = 5 divides n and still has rank 5.
7. n = 6 and n = 12 lose every prime this way, so they print IMPOSSIBLE.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `f` | Fibonacci numbers F(0) to F(119) |
| `p` | primitive parts, `p[n]` = Phi(n) |
| `r` | `p[n]` after the primes of n are removed |
| `L` | smallest prime factor of a number |

Every legal n from 3 to 118 is enumerated by the test suite, so the factor search is checked on the whole input domain.

A script trace for three values:

```
n=8:  F(n)=21                  primitive part=7                   remove primes of 8 -> 7                   answer 7
n=24: F(n)=46368               primitive part=46                  remove 2 and 3 -> 23                      answer 23
n=6:  F(n)=8                   primitive part=4                   remove primes of 6 -> 1                   answer IMPOSSIBLE
```

For n = 8 the part is 7, and 7 first divides F(8). For n = 24 the two leftover primes of n are gone and 23 remains. For n = 6 nothing remains.

## Code

The source is the 602-byte golf (accepted submission 36179216), not a readable first draft. Names are one letter: `d` the input, `f` Fibonacci, `p` primitive parts, `L` the smallest factor, `o` output, `r` the residue, `q` a found factor. It fits the CRLF-normalized 700-byte cap at 632 bytes.

**Tables.** Build Fibonacci numbers and primitive parts once.

```python
f=[0,1]
for i in range(2,119):f+=[f[-1]+f[-2]]
p=[0]*119
for n in range(1,119):
 v=f[n]
 for k in range(1,n):
  if n%k<1:v//=p[k]
 p[n]=v
```

The loop runs over proper divisors only, so each `p[n]` is exact. The tables cost about 118^2 big-integer operations.

**Primality pre-check.** A Fermat test with base 2 exits fast on primes.

```python
def L(n):
 if n<2:return n
 if pow(2,n-1,n)==1:return n
```

A composite that survives falls through to the factor search.

**Factor search.** Pollard rho with bounded passes.

```python
 c=1
 while c<9:
  x=y=2;q=1
  for _ in range(10**5):
   x=(x*x+c)%n;y=(y*y+c)%n;y=(y*y+c)%n;q=gcd(x-y,n)
   if q>1:break
  if 1<q<n:return min(L(q),L(n//q))
  c+=1
 return n
```

The tortoise moves once per round and the hare twice. A found factor splits the number and each half is reduced recursively.

**Answers.** Strip the primes of n, then factor.

```python
o=[]
for n in d[1:d[0]+1]:
 r=p[n]
 if n==5:o+=["5"];continue
 for k in range(2,n+1):
  while n%k<1 and r%k<1:r//=k
 o+=[str(L(r))if r>1 else"IMPOSSIBLE"]
print("\n".join(o))
```

The `n==5` branch is the single exception. An `r` of 1 means no prime has rank n.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(T)` | `O(T)` |
| Tables | `O(118^2)` big-integer operations | `O(118)` numbers |
| Per case | expected `O(r^(1/4))` rho steps | `O(1)` |
| Output | `O(T)` | `O(T)` |

The table shows the tables dominate startup and rho dominates the cases.

| Measure | Big O |
|---|---|
| Time | `O(118^2 + T * r^(1/4))` |
| Space | `O(118 + T)` |

Trial division of the primitive part up to its square root would need about 10^11 steps for n = 109, which is why the rho search matters.

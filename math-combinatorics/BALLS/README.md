# BALLS — Distributing the balls (SPOJ)

https://www.spoj.com/problems/BALLS/

## Problem

Each line gives a count of distinguishable balls `A` and distinguishable cells `B`.
Count the ways to put every ball into a cell so no cell stays empty, modulo `247383691`.

Input contains pairs `A B`, one pair per line, until end of file.
Output prints one remainder per pair on its own line.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Balls `A` | `0 <= A <= 1000000` |
| Cells `B` | `0 <= B <= 100` |
| Modulus `M` | `247383691` (prime) |
| Time limit | `100 ms` |
| Source limit | `1000 bytes` |
| Memory limit | `1536 MB` |

Every input pair stays inside these bounds.

Sample input:

```
12 4 
6 3
```

Sample output:

```
14676024
540
```

## Idea

Count all assignments, then subtract assignments that leave at least one cell empty (inclusion-exclusion).
Like counting painted walls that use every color, you subtract palettes missing one color and add back palettes missing two.

Precompute Pascal's triangle `c` and each number's largest prime factor `f` up to `100`.
For each query, exponentiate only prime bases up to `B` and multiply cached prime powers to get composite powers.
Each query uses at most 25 exponentiations, far faster than checking every power or building a million-row table.

## Why It Works

1. Without the non-empty rule, `A` balls enter `B` cells in `B^A` ways.
2. There are `C(B, j)` ways to pick `j` forbidden cells, leaving `(B - j)^A` assignments.
3. Alternating signs cancel every overcounted empty-cell pattern, leaving `sum_{k=1..B} (-1)^(B - k) * C(B, k) * k^A`.
4. Substituting `k = B - j` turns the sum into powers of `k` for `1 <= k <= B`.
5. When `A = 0` and `B = 0`, one empty assignment satisfies the empty cell list, so the answer is `1`.
6. When `A < B` or `B = 0` with `A > 0`, no valid assignment exists, so the answer is `0`.
7. Adding `M - t` for negative terms keeps the running sum `r` non-negative and inside 64-bit integers.
8. For composite `k`, `k^A = f[k]^A * (k / f[k])^A`, and both factors already sit in `w`.

The table below defines each term in the program.

| Term | Meaning |
| --- | --- |
| `M` | Prime modulus `247383691` stored as `int64` |
| `c[b][k]` | Binomial coefficient `C(b, k) mod M` from Pascal's triangle |
| `f[k]` | Largest prime factor of `k` for `2 <= k <= 100` |
| `w[k]` | Cached power `k^a mod M` for the current query |
| `r` | Non-negative running sum modulo `M` |

Pascal's triangle stays fixed across all queries because `B` never exceeds `100`.

The script-generated trace below evaluates the sample pair `A = 6, B = 3`.

| `k` | `C(3, k)` | `k^6` | Sign | Signed term | Running total |
| --- | --- | --- | --- | --- | --- |
| 1 | 3 | 1 | + | 3 | 3 |
| 2 | 3 | 64 | - | -192 | -189 |
| 3 | 1 | 729 | + | 729 | 540 |

The final remainder for `(6, 3)` is `540 mod 247383691 = 540`.

The script-generated trace below evaluates the sample pair `A = 12, B = 4`.

| `k` | `C(4, k)` | `k^12` | Sign | Signed term | Running total |
| --- | --- | --- | --- | --- | --- |
| 1 | 4 | 1 | - | -4 | -4 |
| 2 | 6 | 4096 | + | 24576 | 24572 |
| 3 | 4 | 531441 | - | -2125764 | -2101192 |
| 4 | 1 | 16777216 | + | 16777216 | 14676024 |

The final remainder for `(12, 4)` is `14676024 mod 247383691 = 14676024`.

## Code

Header, modulus, and shared lookup arrays:

```nim
{.push checks:off.}
{.passC:"-O3".}
const M=247383691'i64
var
 s,l,o=""
 p,a,b:int
 c:array[101,array[101,int64]]
 f:array[101,int]
 w:array[101,int64]
```

These pragmas keep 64-bit arithmetic fast inside the source byte cap.
The arrays fit in about `82 KB` and live outside the query loop.

Building Pascal's triangle `c` and largest-prime-factor table `f`:

```nim
for i in 0..100:
 c[i][0]=1
 for j in 1..i:c[i][j]=(c[i-1][j-1]+c[i-1][j])mod M
 if i>1 and f[i]==0:
  var j=i;while j<=100:f[j]=i;j+=i
```

One outer loop fills both tables for `0 <= i <= 100`.
Precomputing `c` and `f` runs once and takes `O(B_max^2)` work.

Reading all input into `s` and scanning non-negative integers with `ni`:

```nim
while readLine(stdin,l):s.add l;s.add ' '
proc ni(v:var int):bool=
 while p<s.len and s[p]<=' ':inc p
 if p>=s.len:return false
 v=0;while p<s.len and s[p]>' ':v=v*10+int(s[p])-48;inc p
 true
```

Appending a space after each line prevents adjacent tokens from merging.
Cursor `p` skips blank lines, tabs, and carriage returns without allocating tokens.

Computing each query with cached prime powers and buffered output:

```nim
while ni(a)and ni(b):
 var r=0'i64
 if a==0:r=int64(b==0)
 elif a>=b and b>0:
  r=if(b and 1)>0:b.int64 else:M-b
  for k in 2..b:
   if f[k]==k:
    var x=1'i64;var u=k.int64;var e=a
    while e>0:
     if(e and 1)>0:x=x*u mod M
     u=u*u mod M;e=e shr 1
    w[k]=x
   else:w[k]=w[f[k]]*w[k div f[k]]mod M
   let t=c[b][k]*w[k]mod M
   if((b-k)and 1)>0:r+=M-t else:r+=t
  r=r mod M
 o.add $r;o.add '\n'
 if o.len>65536:stdout.write o;o.setLen 0
stdout.write o
```

Starting `r` from the `k = 1` term avoids storing `w[1]`.
For composite `k`, both `f[k]` and `k div f[k]` lie below `k` and multiply in one step.
Buffer `o` flushes past `65536` bytes to keep writes batched and memory bounded.

## Complexity

Let `Q` be the number of input pairs, `B_max = 100`, and `pi(B) <= 25` the count of primes up to `B`.
The table below lists time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Table setup (`c`, `f`) | `O(B_max^2)` | `O(B_max^2)` |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Each query | `O(B + pi(B) log A)` | `O(B_max)` |
| Buffered output | `O(Q)` | `O(1)` (`64 KB` buffer) |
| Total | `O(B_max^2 + Q * (B + pi(B) log A))` | `O(B_max^2 + input bytes)` |

A dynamic programming table over `(A, B)` costs `O(A * B)` time and space, which explodes at `A = 1000000`.
Computing prime powers directly keeps every query fast inside a tiny fixed table.

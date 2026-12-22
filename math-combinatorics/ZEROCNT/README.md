# ZEROCNT — Zero Count (SPOJ)

https://www.spoj.com/problems/ZEROCNT/

## Problem

Given pairs `(N, K)` with `1 < N < 2^31` and `K > 0`, consider all integers from `1` through `N` in binary without leading zeros.

On each binary line, partition consecutive `0` bits into left-to-right groups indexed from `1`. Color every `0` in groups `1, K+1, 2K+1, ...` and output the total number of colored zeros.

The input contains multiple `(N, K)` lines until EOF. For each line, print the answer on its own line.

## Idea

A binary number with `N < 2^31` has at most `31` bits and at most `15` separate zero groups. Any `K >= 15` colors only the first zero group, so clamping `k = min(K, 15)` preserves the exact answer.

Precompute a suffix table `s[k][b][r]` for `k in 1..15`, `b in 0..30`, and `r in 0..k-1`. Each entry sums colored zeros across all `2^b` binary suffixes of length `b`. It assumes a previous bit `1` and `r` completed groups modulo `k`.

For a previous bit of `0`, the suffix count `t[k][b][r]` shares the exact same `0`-branch as `s[k][b][r]` and shifts `r` only on the `1`-branch. This gives `t[k][b][r] = s[k][b][r] - s[k][b-1][r] + s[k][b-1][(r+1) mod k]` for `b >= 1`, so one table stores both states.

## Why It Works

For every `b >= 2`, expanding `s[k][b][r]` splits the `2^b` suffixes by their first bit. Choosing `0` contributes `2^(b-1)` immediate colored zeros when `r = 0` plus `t[k][b-1][r]`, while choosing `1` contributes `s[k][b-1][r]`.

Substituting the `t` identity yields a closed recurrence in `s` alone.

```nim
for k in 1..15:
 s[k][1][0]=1
 for b in 2..30:
  for r in 0..<k:s[k][b][r]=2*s[k][b-1][r]-s[k][b-2][r]+s[k][b-2][(r+1)mod k]+ord(r<1)shl(b-1)
```

At query time, the loop scans bits `i = 30` down to `0` using three states: `z = 0` (before leading `1`), `z = 1` (previous `1`), and `z = 2` (previous `0`). It also tracks `g`, the colored zeros in the matching prefix of `N`, and `r`, the completed group count modulo `k`.

When bit `i` of `N` is `1`, taking `0` at position `i` covers all `2^i` completions strictly below `N`:

- If `z = 0`, the leading `1` falls strictly below position `i`, so the sum adds `s[k][p][0]` for every `p in 0..<i`.
- If `z > 0`, the `0` at position `i` adds `(g + ord(r < 1)) * 2^i` plus `t[k][i][r]`.

After each `1`-bit transition in the prefix, `r` advances modulo `k` only when `z = 2`, because that closes a zero group. Adding `g` at the end includes `N` itself.

## Code

The implementation keeps one 3D `int64` table and uses `scanf` for fast EOF-terminated input under the 700-byte source cap.

```nim
{.push checks:off.}
{.passC:"-O3".}
proc sc(f:cstring,a,b:ptr int64):cint{.importc:"scanf".}
var s:array[16,array[31,array[16,int64]]]
var n,K,k,a,g,r,z:int64
for k in 1..15:
 s[k][1][0]=1
 for b in 2..30:
  for r in 0..<k:s[k][b][r]=2*s[k][b-1][r]-s[k][b-2][r]+s[k][b-2][(r+1)mod k]+ord(r<1)shl(b-1)
while sc("%lld%lld",addr n,addr K)==2:
 k=min(K,15);a=0;g=0;r=0;z=0
 for i in countdown(30,0):
  if(n shr i and 1)>0:
   if z>0:
    a+=(g+ord(r<1))shl i+s[k][i][r];if i>0:a+=s[k][i-1][(r+1)mod k]-s[k][i-1][r]
   else:
    for p in 0..<i:a+=s[k][p][0]
   if z>1:r=(r+1)mod k
   z=1
  elif z>0:g+=ord(r<1);z=2
 echo a+g
```

## Complexity

Let `B = 31` be the bit width of `N` and `M = 15` be the clamped period cap. The table below summarizes time and space costs across phases.

| Phase | Time | Space |
| --- | --- | --- |
| Table precomputation | `O(M^2 * B)` | `O(M^2 * B)` |
| Single query `(N, K)` | `O(B)` | `O(1)` |
| `Q` queries total | `O(M^2 * B + Q * B)` | `O(M^2 * B)` |

The table holds `16 * 31 * 16 = 7936` 64-bit integers, and each query executes at most `31` loop iterations.

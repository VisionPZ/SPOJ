# SQ2SQ — SQUARE TO SQUARE (SPOJ)

https://www.spoj.com/problems/SQ2SQ/

## Problem

An S2S number is a perfect square whose decimal digits rearrange into a different perfect square without adding leading zeros. Given two positions `X` and `Y`, print the `X`-th through `Y`-th S2S numbers in ascending order.

Input consists of two integers `X` and `Y` on one line, separated by whitespace. Output prints each S2S number from index `X` to index `Y` inclusive, one per line.

These limits define the valid input range and judge caps.

| Item | Value |
|---|---|
| Term bound | Each printed term is at most `10^12` |
| Total S2S terms | `953065` (from `144` to `999992000016`) |
| Excluded examples | `1` and `100`, `9` and `900` (leading zeros dropped) |
| Time limit | `0.100s` (minimum of `0.100s-2.029s`) |
| Memory limit | `1536MB` |
| Source limit | `500B` |

The largest valid root below `10^12` is `999999`, since `1000000^2` is unique.

Sample input:

```text
1 3
```

Sample output:

```text
144
169
196
```

## Idea

Think of sorting books onto shelves by their exact letter counts: two squares match when they carry the same multiset of digits. The program packs each square's ten digit counts into one 40-bit integer (one nibble per digit). It counts matching keys in a flat hash table, then prints every square whose key appears at least twice.

Checking each root `r` from `10` to `999999` takes constant work per root instead of sorting strings. That keeps the work linear in the number of roots and skips sorting altogether.

## Why It Works

1. Every square below `10^12` has at most `12` decimal digits, so each digit count fits in `4` bits (`0..15`).
2. Summing `1 << (4 * digit)` produces a unique 40-bit signature `k` with zero collisions between distinct digit multisets.
3. Squares `1` through `81` cannot match any other square, and `10^12` has one `1` and twelve `0`s with no match.
4. Zero-padded 3-digit chunks speed up counting via table `T[0..999]`. Subtracting `(s < 10) + (s < 100)` strips extra leading zeros.
5. Storing each root's hash slot in `P[r]` lets the second pass filter in ascending order without recomputing digits or sorting.

This table maps each key component to its role.

| Term | Meaning |
|---|---|
| `T[x]` | Packed 4-bit digit counts for the 3-digit zero-padded string of `x` |
| `k` | Exact 40-bit digit-count signature of `r * r` |
| `H[h]` | Hash-table key stored at slot `h` (`0` means empty) |
| `C[h]` | Number of squares sharing signature `H[h]` |
| `P[r]` | Hash-table slot assigned to root `r` in pass one |
| `O` | Output buffer flushed once with `fwrite` |

Leading zeros inside the table disappear once the top chunk subtracts one or two from nibble `0`.

Worked example for two 5-digit matching squares `10201 = 101^2` and `12100 = 110^2`, plus the first three S2S numbers:

| Root `r` | Square `s` | Digit counts | Signature `k` |
|---|---|---|---|
| `12` | `144` | `1:1, 4:2` | `0x0000020010` |
| `13` | `169` | `1:1, 6:1, 9:1` | `0x1001000010` |
| `14` | `196` | `1:1, 6:1, 9:1` | `0x1001000010` |
| `21` | `441` | `1:1, 4:2` | `0x0000020010` |
| `31` | `961` | `1:1, 6:1, 9:1` | `0x1001000010` |
| `101` | `10201` | `0:2, 1:2, 2:1` | `0x0000000122` |
| `110` | `12100` | `0:2, 1:2, 2:1` | `0x0000000122` |

Splitting into base-1000 chunks maps `10201` to `T[201]+T[10]-1 = 0x111+0x12-1 = 0x122`. Likewise, `12100` maps to `T[100]+T[12]-1 = 0x12+0x111-1 = 0x122`.

Notice that `100` has signature `0x0000000012` while `1` has `0x0000000010`, so they never collide.

## Code

Header and static tables hold the hash map, root slots, and one 16 MB output buffer.

```cpp
#include<cstdio>
long long H[1<<19],T[1000],s,k,x,y,i,r;
int C[1<<19],P[1<<20],h;char O[1<<24],*q=O;
```

- `H` and `C` size to `524288` slots for `162069` unique keys (load factor about `0.31`).
- `O` holds `16 MB`, above the `11.98 MB` maximum output for all `953065` terms.
- Global zero initialization sets `x` and `y` to `0`, so empty input outputs nothing.

Input reading and table setup precompute the 3-digit chunk signatures.

```cpp
int main(){scanf("%lld%lld",&x,&y);
for(;r<1e3;r++)T[r]=(1LL<<r/100*4)+(1LL<<r/10%10*4)+(1LL<<r%10*4);
```

- `scanf` skips leading spaces, tabs, blank lines, CRLF, and parses leading zeros in base 10.
- Loop runs `1000` times and fits in L1 cache (`8 KB`).
- Maximum shift is `9 * 4 = 36`, safe inside signed 64-bit integers.

Pass one computes every signature, probes the hash table, and saves the slot index.

```cpp
for(r=10;r<1e6;r++){for(s=r*r,k=0;s>999;s/=1000)k+=T[s%1000];k+=T[s]-(s<10)-(s<100);for(h=k*0x9e3779b97f4a7ULL>>45;H[h]&&H[h]!=k;h=(h+1)&524287);H[h]=k;C[h]++;P[r]=h;}
```

- Runs `999990` roots in ascending order (`10` through `999999`).
- Multiplying by `0x9e3779b97f4a7ULL` and shifting right `45` spreads sparse keys across `524288` slots.
- Subtracting `(s<10)-(s<100)` removes artificial leading zeros from the final top chunk.

Pass two scans roots in ascending order, buffers terms in `[x, y]`, and writes once.

```cpp
for(r=10;r<1e6;r++)if(C[P[r]]>1&&++i>=x){if(i>y)break;q+=sprintf(q,"%lld\n",r*r);}
fwrite(O,1,q-O,stdout);}
```

- `P[r]` skips both digit extraction and hash probing in pass two.
- Checking `i > y` stops early once the requested slice ends.
- One `fwrite` sends the entire output block in a single write call.

## Complexity

Let `R = 10^6` be the root bound, `D = 12` be the maximum digit count, and `K = 953065` be the S2S count.

This table breaks down time and space across each phase.

| Phase | Time | Space |
|---|---|---|
| Table `T` setup | `O(1000)` | `O(1000)` |
| Pass 1 (signature + hash) | `O(R * D / 3)` | `O(2^19 + R)` |
| Pass 2 (filter + buffer) | `O(R + min(K, Y - X + 1) * D)` | `O(2^24)` |
| Total | `O(R * D)` | `O(R + 2^24)` |

Naive string sorting takes `O(R * D log D)` plus dynamic allocations. Generating all digit permutations takes `O(R * D!)`. The packed 40-bit signature and flat tables run in linear time using `26 MB` of static memory.

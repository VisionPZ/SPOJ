# DIGCNT — digit count (SPOJ)

<https://www.spoj.com/problems/DIGCNT/>

## Problem

Given two integers `a` and `b`, write every integer between `a` and `b` inclusive and count how often each digit from `1` to `9` appears. Zero is ignored, and pairs stop when `a` equals `0`.

Each input line holds two integers `a` and `b` with `1 <= a, b <= 10^16`. For each pair, print nine counts for digits `1` through `9` separated by single spaces. The endpoints can arrive in either order.

The constraints set the integer width and source-size budget.

| item | limit |
| --- | --- |
| input lines | up to 500 |
| endpoints `a`, `b` | `1` to `10^16` |
| reported digits | `1` through `9` |
| judge limits | 1 s, 1536 MB, 290 B source |

A single query can span `10^16` numbers, so the program cannot visit each integer.

Sample input:

```text
1 10
0 0
```

Sample output:

```text
2 1 1 1 1 1 1 1 1
```

## Idea

Counting one digit across a range works like counting house numbers on a street, one decimal place (ones, tens, hundreds) at a time. The algorithm is recursive positional digit counting, which sums how often digit `d` appears at each power of ten `p` in `O(1)` per place. One query costs at most `9 * 17 = 153` steps, while listing every integer in `[a, b]` costs `O(|b - a|)` and times out at `10^16`.

This place-value sum turns a `10^16` range into a few dozen integer divisions.

## Why It Works

1. Every nonzero digit from `1` to `n` sits at one power of ten `p = 10^k <= n`.
2. At place `p`, the digit cycles every `10 * p` integers: `p` zeros, `p` ones, up to `p` nines.
3. Let `q = n / p` (floor division), so `q / 10` counts complete cycles before the current block.
4. Adding `9 - d` before dividing by `10` adds one full block of `p` only when `q % 10 > d`.
5. When `q % 10 == d`, the partial block contributes `n % p + 1` extra copies of `d`.
6. Subtracting `f(min(a, b) - 1, d)` from `f(max(a, b), d)` gives the inclusive range count for digit `d`.

The table maps each term in `f(n, d, p)` to its role.

| term | meaning |
| --- | --- |
| `p` | current power of ten, starting at `1` |
| `n / p` | integer quotient shifting the target place to the ones digit |
| `(n / p + 9 - d) / 10 * p` | full blocks of `p` where digit `d` appears at place `p` |
| `(n / p % 10 == d) * (n % p + 1)` | partial block contribution when the current digit equals `d` |

Each term handles one piece of the repeating block pattern without leading-zero adjustments because `d >= 1`.

A script trace of digit `2` on the range `1024..1032` compares `f(1032, 2)` and `f(1023, 2)`.

| `p` | `1032 / p` | digit | `1032 % p` | part for `1032` | `1023 / p` | digit | `1023 % p` | part for `1023` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `1` | `1032` | `2` | `0` | `104` | `1023` | `3` | `0` | `103` |
| `10` | `103` | `3` | `2` | `110` | `102` | `2` | `3` | `104` |
| `100` | `10` | `0` | `32` | `100` | `10` | `0` | `23` | `100` |
| `1000` | `1` | `1` | `32` | `0` | `1` | `1` | `23` | `0` |

Summing gives `f(1032, 2) = 314` and `f(1023, 2) = 307`, so `314 - 307 = 7` twos appear in `1024..1032`.

For `n = 10^16`, `p` stops at `10^17`, and the maximum count is `16000000000000001`. Signed 64-bit integers hold up to `9.22 * 10^18`, so no intermediate overflows.

## Code

**Headers and integer alias.** Load stream I/O and alias `L` to a 64-bit signed integer.

```cpp
#include<iostream>
using namespace std;
using L=long long;
```

`long long` holds endpoints up to `10^16`, place values up to `10^17`, and counts near `1.6 * 10^16`.
Using `cin` skips spaces, tabs, blank lines, and line endings automatically.
This setup runs once in `O(1)` space.

**Positional count function.** Count digit `d` in `1..n` across all powers of ten `p`.

```cpp
L f(L n,L d,L p=1){return p>n?0:(n/p+9-d)/10*p+(n/p%10==d)*(n%p+1)+f(n,d,p*10);}
```

The recursion stops when `p > n`, which runs at most `18` calls for `n <= 10^16`.
`(n/p+9-d)/10*p` folds the `q % 10 > d` and `q % 10 <= d` cases into one expression.
Each call does constant arithmetic, so the function costs `O(log n)` time and stack depth.

**Main loop.** Read endpoint pairs until `a` is `0` or input ends, then print nine counts.

```cpp
int main(){L a,b,d;while(cin>>a>>b&&a)for(d=0;d++<9;)cout<<f(max(a,b),d)-f(min(a,b)-1,d)<<" \n"[d>8];}
```

`max(a, b)` and `min(a, b)` handle reversed pairs where `a > b`.
`" \n"[d>8]` puts a single space between numbers and a newline after digit `9`.
Each query invokes `f` 18 times, costing `O(9 * log b)` time and `O(1)` extra space.

## Complexity

Each query reads two integers and evaluates 18 short recursions.

| phase | time | space |
| --- | --- | --- |
| read pair `a`, `b` | `O(1)` per query | `O(1)` |
| count digits `1..9` | `O(9 * log b)` per query | `O(log b)` stack |
| print nine totals | `O(1)` per query | `O(1)` |

Total work scales only with the query count `q` and the digit length of the largest endpoint `b`.

| measure | Big O |
| --- | --- |
| time | `O(q * log b)` |
| space | `O(log b)` |

Listing every integer in `[a, b]` costs `O(|b - a|)` per query, whereas positional counting runs in at most 18 steps per digit.

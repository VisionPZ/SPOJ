# DEC_BIN — Terminating or Non-Terminating (SPOJ)

https://www.spoj.com/problems/DEC_BIN/

## Problem

Given a decimal number on each line, print `1` if its binary expansion terminates and `0` if it repeats forever.

Each input line holds one decimal string of at most 500 characters, with no extra spaces, ending at end of file. Output one line containing `1` for terminating or `0` for non-terminating.

The table lists the problem constraints and judge limits.

| Item | Limit |
| --- | --- |
| Line length | at most 500 characters |
| Input end | EOF |
| Time limit | 302 ms |
| Memory limit | 1536 MB |
| Source limit | 1000 bytes |

The problem gives one sample case.

Sample input:

```text
457788832157.625
```

Sample output:

```text
1
```

## Idea

Think of canceling matching factors on a paper fraction before you divide. A decimal fraction uses base 10 (`2 * 5`), so its binary form ends if every factor of 5 in the denominator cancels out.

Strip trailing zeros from the fractional part, pack the remaining `n` digits into base-`10^9` chunks, and divide out `5^9` per round. Each line runs in `O((n / 9)^2)` chunk steps instead of floating-point rounding or single-digit loops. A naive digit-by-digit loop takes `O(n^2)` steps, which is 81 times more work per 500-digit line.

One short rule decides the whole problem: the binary expansion terminates if and only if `5^n` divides the stripped fractional integer.

## Why It Works

1. Any integer part has denominator 1, so only the fractional digits after the dot matter.
2. Trailing zeros multiply numerator and denominator by 10, so stripping them preserves the exact value.
3. With `n` digits left after the dot, the value is `I + F / (2^n * 5^n)`.
4. A reduced fraction ends in base 2 if and only if its denominator is a power of 2, so `5^n` must divide `F`.
5. Since `10^9 = 2^9 * 5^9`, any `5^s` with `s <= 9` divides `10^9`.
6. Therefore `F mod 5^s` equals `a[0] mod 5^s`, where `a[0]` is the lowest base-`10^9` chunk.
7. When `a[0] % 5^s == 0`, dividing all chunks by `5^s` is exact and lowers the required power to `n - s`.
8. Exact integer arithmetic avoids IEEE-754 rounding errors and handles all 498 fractional digits safely.

The table maps each term in the proof to its role.

| Term | Meaning |
| --- | --- |
| `n` | count of fractional digits after stripping trailing zeros |
| `F` | integer formed by those `n` digits |
| `a[0]` | lowest 9 decimal digits of `F` |
| `s` | chunk exponent, equal to `min(n, 9)` |
| `d` | divisor `5^s`, at most `1953125` |

One test on `a[0]` rejects almost every non-terminating number in a single remainder step.

The trace below follows three concrete inputs through the exact chunk loop.

| Input | `n` | Round | `s` | `d = 5^s` | `a[0] % d` | Quotient after divide | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `457788832157.625` | 3 | 1 | 3 | 125 | 0 | 5 | `1` |
| `0.1001953125` | 10 | 1 | 9 | 1953125 | 0 | 513 | continue |
| `0.1001953125` | 1 | 2 | 1 | 5 | 3 | stop | `0` |
| `7.2` | 1 | 1 | 1 | 5 | 2 | stop | `0` |

Notice how `0.1001953125` passes the first 9-digit check before failing on the leftover digit `1`.

## Code

Fixed global buffers hold up to 64 base-`10^9` limbs (576 digits) and 64 KiB input and output blocks.

```cpp
#include <cstdio>
unsigned a[64];
char f[1024],ib[1<<16],ob[1<<16];
```

`ok` strips trailing ASCII `'0'` (`48`), returns `1` for integers, and packs the remaining digits from right to left into base-`10^9` chunks. Packing takes `O(n)` time and avoids leading-zero padding errors.

```cpp
int ok(int n){
while(n&&f[n-1]==48)--n;
if(!n)return 1;
int m=0;
for(int i=n;i>0;i-=9){
unsigned v=0;
for(int j=i>9?i-9:0;j<i;++j)v=v*10+f[j]-48;
a[m++]=v;
}
```

The division loop strips up to nine factors of `5` per round using `64`-bit intermediates so `r * 10^9 + a[i]` stays below `2^51`. It stops immediately on a nonzero remainder and trims zero top limbs to shrink later rounds.

```cpp
while(n){
int s=n<9?n:9,k=s;
unsigned d=1;
while(k--)d*=5;
if(a[0]%d)return 0;
unsigned long long r=0;
for(int i=m-1;i>=0;--i)r=r*1000000000ULL+a[i],a[i]=r/d,r%=d;
while(m&&!a[m-1])--m;
n-=s;
}
return 1;
}
```

`main` reads stdin in `64` KiB blocks, records digits only after `'.'` (`46`), and writes answers into a `64` KiB output buffer. Checking `c < 33` handles newlines, carriage returns, spaces, and tabs, and the final `if (tok)` handles EOF without a trailing newline.

```cpp
int main(){
int dot=0,tok=0,len=0,out=0;
size_t got;
while((got=fread(ib,1,1<<16,stdin)))
for(size_t i=0;i<got;++i){
unsigned char c=ib[i];
if(c<33){
if(tok)ob[out++]=ok(len)+48,ob[out++]=10,dot=tok=len=0;
if(out>65530)fwrite(ob,1,out,stdout),out=0;
}else{
tok=1;
if(c==46)dot=1;
else if(dot&&c>47&&c<58)f[len++]=c;
}
}
if(tok)ob[out++]=ok(len)+48,ob[out++]=10;
if(out)fwrite(ob,1,out,stdout);
}
```

## Complexity

The table reports time and space for each phase on a line with `n` fractional digits and `L` total input bytes.

| Phase | Time | Space |
| --- | --- | --- |
| Stream scan and buffering | `O(L)` | `O(1)` (`128` KiB buffers) |
| Strip zeros and pack chunks | `O(n)` | `O(n / 9)` (`64` words) |
| Exact `5^9` division rounds | `O((n / 9)^2)` worst case | `O(1)` extra |
| Total per line (`n <= 498`) | `O((n / 9)^2)` (at most 1,568 chunk divisions) | `O(1)` fixed memory |

A naive single-digit loop uses `O(n^2)` steps (up to 125,000 digit steps per line), whereas base-`10^9` chunks finish 81 times fewer divisions. Fixed buffers keep memory flat across any number of input lines.

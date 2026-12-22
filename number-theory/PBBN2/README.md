# PBBN2 — Print Big Binary Numbers (SPOJ)

<https://www.spoj.com/problems/PBBN2/>

## Problem

For each test case, you are given four integers $A$, $B$, $C$, and $D$. Compute $N = A^B \oplus C^D$ (bitwise XOR), slice $N$ into 16,384-bit digits (base $2^{16384}$), sum those digits, and print the sum in base 10.

The input starts with $T$, the number of test cases, followed by $T$ lines containing $A$, $B$, $C$, and $D$ in base 10. Output one base-10 integer per test case with no leading zeros.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | $1 < T \le 321$ |
| Operands | $1 < A, B, C, D \le 10^4$ |
| Judge limit | 1.5 s, 1536 MB, 50000 B source |

Because $10000^{10000}$ reaches 132,878 bits and there can be 321 cases per run, both the exponentiation and the final 4,933-digit base conversion have to avoid quadratic loops.

The sample case:

```
2
7 3 5 4
1234 5678 9012 4444
```

```
806
1194204158794232147799<...snip...>9938532444216215551948305
```

## Idea

Think of computing a huge power like copying a stack of sheets by folding and doubling instead of adding one sheet at a time. Left-to-right binary exponentiation builds $A^B$ using at most 13 squarings of the growing number, and every set bit in $B$ only multiplies by the tiny scalar $A \le 10^4$, which folds straight into the carry pass.

For big squarings, a packed real-to-complex FFT runs in $O(L \log L)$ time in base $2^{17}$ with balanced signed digits in $[-2^{16}, 2^{16}-1]$. Naive repeated multiplication by $A$ takes $O(B \cdot L)$ work per power and misses the 1.5-second limit across 321 maximum test cases. Once $A^B$ and $C^D$ are XORed word-by-word, the at most 9 chunks of 16,384 bits are summed and converted to decimal with a 5-level binary tree in base $10^4$ using precomputed DFTs of $2^{2048}$, $2^{4096}$, and $2^{8192}$.

## Why It Works

1. Any factor of 2 in the base can be pulled out before exponentiation: $(2^s \cdot a_{\text{odd}})^B = a_{\text{odd}}^B \ll (s \cdot B)$, which shrinks the exponentiation length and skips pure powers of 2 completely.
2. In balanced signed base $2^{17}$, the largest half-power ($9999^{5000}$) takes at most 3,909 digits, so its square has length at most 7,818 and fits in a single 8,192-point real FFT (computed via one 4,096-point complex FFT).
3. Every digit satisfies $|d_i| \le 2^{16}$, so each exact convolution entry is bounded by $3909 \cdot 2^{32} < 2^{44}$, leaving 9 bits of headroom inside IEEE-754 `double` (53-bit mantissa) and rounding error far below 0.5.
4. Slicing by $2^{16384} = 2^{512 \cdot 32}$ aligns directly on 32-bit word boundaries: word `i` of $A^B \oplus C^D$ lands in chunk word `i & 511`.
5. Summing at most 9 chunks yields a value below $9 \cdot 2^{16384}$, which fits in 512 words plus a small `top` carry in $[0, 8]$. Splitting the 512 words into 32 blocks of 512 bits converts to base $10^4$ in a balanced tree and prints four ASCII characters at a time from a lookup table.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `FFT_BASE = 2^17` | radix for balanced signed exponentiation digits |
| `XOR_WORDS = 4608` | 9 chunks of 512 32-bit words covering 132,878 bits |
| `DEC_BASE = 10000` | decimal conversion radix with precomputed 4-digit table |
| `pow2_dig[lv]` | precomputed $2^{512 \cdot 2^{lv}}$ in base $10^4$ for tree merging |

Keeping both the exponentiation and decimal conversion inside fixed static arrays removes heap traffic across all 321 test cases.

A script-traced worked example from `gen.py`:

```
7^3 = 343, 5^4 = 625, xor = 806, CHK = 806
1234^5678 bits=58309, 9012^4444 bits=58384, xor bits=58384, chunks=4, len=4933, prefix=1194204158794232147799, suffix=9938532444216215551948305
```

Case 1 fits inside one 16,384-bit chunk so `CHK` returns 806 directly; case 2 spans four chunks whose sum has the exact 4,933 digits checked by the sample statement.

## Code

**Packed real squaring FFT.** Evaluates the square of a real polynomial of length up to 4,096 using one half-size complex FFT of length up to 4,096.

```cpp
static void real_square_fft(const int64_t *in, int in_len, double *out, int m) {
    int n = m >> 1;
    for (int i = 0; i < n; ++i) {
        int e = i << 1;
        work_a[i].r = (e < in_len) ? (double)in[e] : 0.0;
        work_a[i].i = (e + 1 < in_len) ? (double)in[e + 1] : 0.0;
    }
    fft_exec(work_a, n, 0);
    double r0 = work_a[0].r;
    double i0 = work_a[0].i;
    double f0 = (r0 + i0) * (r0 + i0);
    double fn = (r0 - i0) * (r0 - i0);
    work_a[0].r = (f0 + fn) * 0.5;
    work_a[0].i = (f0 - fn) * 0.5;
    int h = n >> 1;
    if (h >= 1) {
        double hr = work_a[h].r;
        double hi = work_a[h].i;
        work_a[h].r = hr * hr - hi * hi;
        work_a[h].i = 2.0 * hr * hi;
    }
```

The even and odd inputs share the real and imaginary slots of `work_a`, cutting the FFT size in half. All twiddle factors are reused directly from `fft_root + n`, so no `cos` or `sin` calls run after startup.

**Bit-aligned XOR streaming.** Converts balanced base-$2^{17}$ digits back into unsigned bits and XORs them directly into `xor_buf` shifted by `s * B`.

```cpp
    int64_t carry = 0;
    uint64_t acc = 0;
    for (int i = 0; i < len || carry != 0; ++i) {
        int64_t t = carry;
        if (i < len) {
            t += buf[i];
        }
        int64_t u;
        if (t < 0) {
            carry = (t - FFT_MASK) / FFT_BASE;
            u = t - carry * FFT_BASE;
        } else {
            carry = t >> FFT_BASE_BITS;
            u = t - (carry << FFT_BASE_BITS);
        }
        acc |= ((uint64_t)u) << nbits;
        nbits += FFT_BASE_BITS;
        if (nbits >= 32) {
            xor_buf[idx++] ^= (uint32_t)acc;
            acc >>= 32;
            nbits -= 32;
        }
    }
```

Seeding `nbits` with `total_shift & 31` aligns the very first emitted word without a separate shift branch. `nbits` stays at most 31 before adding 17 bits, so the 64-bit accumulator never overflows.

## Complexity

Let $L = \lceil \max(B \log_2 A, D \log_2 C) \rceil \le 132{,}878$ be the maximum bit length and $K = 16{,}384$ the chunk width.

| Phase | Time | Space |
|---|---|---|
| Input read | $O(T)$ buffered `fread` | 64 KB buffer |
| Exponentiation | $O(L \log L)$ per power | $O(L)$ static arrays |
| XOR and chunk sum | $O(L / 32)$ per case | 18 KB `xor_buf` + 4 KB `chunk_acc` |
| Decimal conversion | $O(K \log^2 K)$ with cached DFTs | $O(K)$ static buffers |
| Output write | $O(K \log_{10} 2)$ via `dig4_table` | 256 KB buffer |

Each squaring step doubles the active length, so the geometric series of FFT sizes sums to twice the final step.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | $O(T \cdot L \log L)$ |
| Space | $O(L)$ |

Naive repeated multiplication takes $O(T \cdot B \cdot L)$ time, which scales poorly at $B = 10^4$; packed real FFT exponentiation and tree base conversion stay well inside the 1.5-second limit.

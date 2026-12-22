# PWSUMF — Fibonacci Power Sum (SPOJ)

https://www.spoj.com/problems/PWSUMF/

## Problem

The input holds a sequence of positive integers `N`, one per line.
For the `k`-th line (1-indexed), compute `Sum(Fib(i)^k for i in [1..N])` modulo `1000000007`.
Fibonacci starts with `Fib(0) = 0`, `Fib(1) = 1`, and `Fib(i) = Fib(i-1) + Fib(i-2)`.

Input contains up to 100000 lines, each holding one integer `N` chosen uniformly at random.
Output prints one integer modulo `1000000007` per line, matching the input line index `k`.

The table below lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Lines `k` | Up to 100000 |
| Upper bound `N` | `1 <= N <= 10^9` |
| Modulus | `1000000007` (prime) |
| Time limit | 10000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

These limits make naive term-by-term summation impossible when `N` reaches `10^9`.

Sample input:

```
6
6
6
```

Sample output:

```
20
104
674
```

## Idea

Think of expanding a power of a difference like splitting a wave into pure tones and summing each tone directly.
Binet's formula writes every `Fib(i)` as a difference of two powers, so `Fib(i)^k` expands into `k + 1` geometric series.
Conjugate symmetry pairs each term with its mirror and collapses every pair into real Lucas or Fibonacci numbers modulo `1000000007`.

Each line `k` costs `O(k)` work using precomputed inverse factorials, precomputed denominator inverses, and `O(1)` recurrence steps.
A naive sum over `1..N` takes `O(N)` per line and times out immediately when `N = 10^9`.
Even pairing with fast doubling keeps the per-line cost at `k / 2` terms with no modular divisions inside the loop.

## Why It Works

1. Binet's formula states `Fib(i) = (alpha^i - beta^i) / sqrt(5)` where `alpha = (1 + sqrt(5)) / 2` and `beta = (1 - sqrt(5)) / 2`.
   Notice that `alpha * beta = -1` and `alpha + beta = 1`.
2. Expanding `Fib(i)^k` with the binomial theorem yields `5^(-k/2) * Sum(C(k, j) * (-1)^(k-j) * r_j^i)` where `r_j = (-1)^(k-j) * alpha^(2j - k)`.
   Each term `r_j` satisfies a geometric series sum over `i = 1..N`.
3. Pairing index `j` with its mirror `k - j` cancels every `sqrt(5)` factor modulo `1000000007`.
   For even `k = 2h`, each pair uses Lucas numbers `L_(2tN)` and `L_(2t(N+1))` with denominator `2 - (-1)^(h+t) * L_(2t)`.
4. For odd `k = 2h + 1`, each pair uses Fibonacci numbers `F_((2t+1)N)` and `F_((2t+1)(N+1))` with denominator `L_(2t+1)`.
   The middle term `j = h` for even `k` evaluates directly to `N` when `h` is even, or `-(N mod 2)` plus the pair-offset correction.
5. For `k = 1`, the sum simplifies to `F_(N+1) + F_N - 1`.
   For `k = 2`, the sum simplifies to `F_N * F_(N+1)`.
6. Fast doubling computes `(F_N, L_N)` and `(F_(N+1), L_(N+1))` in `O(log N)` steps.
   From `L_N` and `L_(N+1)`, we derive `L_(2N)`, `L_(2N+2)`, `L_(4N)`, `L_(4N+4)`, `L_(8N)`, and `L_(8N+8)` in a few multiplies.
7. Every denominator `2 - L_(2t)`, `2 + L_(2t)`, and `L_(2t+1)` is independent of `N` and nonzero for all `k <= 200000`.
   Batch inversion computes all denominator inverses once before answering queries.
8. Both `L_(2tN)` and `F_((2t+1)N)` satisfy a stride-4 recurrence with multiplier `L_(8N)`.
   Splitting terms by parity of `t` keeps each lane sign-uniform and lets two-lane SSE2 Montgomery arithmetic advance both streams in lockstep.
9. Montgomery multiplication with `R = 2^32` replaces slow 64-bit modulo instructions with 32-bit products and shifts.
   Lazy accumulation in 64-bit vector lanes stays strictly below `2^64` for 6 even steps or 4 odd steps before one modulo reduction.
10. A CPU-time guard stops before the 10-second limit and flushes all completed lines so partial challenge runs score cleanly.

The table below defines each term in the solver.

| Symbol or name | Meaning |
| --- | --- |
| `ModVal` | Prime modulus `1000000007` |
| `MontNegInv` | Constant satisfying `ModVal * MontNegInv = -1 (mod 2^32)` |
| `MontR2` | Value `2^64 mod ModVal` for Montgomery conversion |
| `invFactEven`, `invFactOdd` | Parity-split inverse factorials in Montgomery form |
| `invEvenMinusEven`, `invEvenMinusOdd` | Parity-split inverses of `2 - L_(2t)` in Montgomery form |
| `invEvenPlusEven`, `invEvenPlusOdd` | Parity-split inverses of `2 + L_(2t)` in Montgomery form |
| `invOddLucasEven`, `invOddLucasOdd` | Parity-split inverses of `L_(2t+1)` in Montgomery form |
| `FlushBlockBytes` | Output buffer flush threshold (`1u << 18` bytes) |
| `SafeCpuBudgetSec` | Clean flush cutoff at `8.8` seconds |

Every lookup table stays in memory once built and serves every line in sequential order.

For the sample input `6, 6, 6`, the first six Fibonacci numbers are `1, 1, 2, 3, 5, 8`.
- Line `k = 1`: `1^1 + 1^1 + 2^1 + 3^1 + 5^1 + 8^1 = 20`.
- Line `k = 2`: `1^2 + 1^2 + 2^2 + 3^2 + 5^2 + 8^2 = 1 + 1 + 4 + 9 + 25 + 64 = 104` (equals `F_6 * F_7 = 8 * 13`).
- Line `k = 3`: `1^3 + 1^3 + 2^3 + 3^3 + 5^3 + 8^3 = 1 + 1 + 8 + 27 + 125 + 512 = 674`.

Using the odd-`k` pair formula at `k = 3, h = 1, N = 6`:
- Term `t = 0`: `C(3, 2) * (F_6 - F_7 + F_1) / L_1 = 3 * (8 - 13 + 1) / 1 = -12`.
- Term `t = 1`: `C(3, 3) * (F_18 + F_21 - F_3) / L_3 = 1 * (2584 + 10946 - 2) / 4 = 3382`.
- Result: `(-12 + 3382) / 5 = 3370 / 5 = 674`.

## Code

Bulk input reads the full stream into one buffer with `fread` before parsing integers.

```cpp
std::vector<char> readAllStdin() {
  std::vector<char> inputData;
  inputData.reserve(ReadChunkBytes);
  char chunkBuf[ReadChunkBytes];
  while (true) {
    size_t bytesRead = std::fread(chunkBuf, 1, ReadChunkBytes, stdin);
    if (bytesRead == 0) {
      break;
    }
    inputData.insert(inputData.end(), chunkBuf, chunkBuf + bytesRead);
  }
  return inputData;
}
```

This avoids per-line syscall overhead and handles arbitrary whitespace, `CRLF`, leading zeros, and missing trailing newlines.
Total cost is linear in the input byte count.

Fast doubling computes `(F_N, L_N)` modulo `1000000007` in one pass over the bits of `N`.

```cpp
void fibLucas(int64_t indexVal, uint32_t &outFib, uint32_t &outLuc) {
  if (indexVal == 0) {
    outFib = 0U;
    outLuc = 2U;
    return;
  }
  uint64_t fibA = 0ULL;
  uint64_t fibB = 1ULL;
  int64_t bitMask = 1LL << 62;
  while ((indexVal & bitMask) == 0) {
    bitMask >>= 1;
  }
  while (bitMask > 0) {
    uint64_t twiceBMinusA = fibB + fibB + ModVal - fibA;
    uint64_t nextC = (fibA * twiceBMinusA) % ModVal;
    uint64_t nextD = (fibA * fibA + fibB * fibB) % ModVal;
    if ((indexVal & bitMask) != 0) {
      fibA = nextD;
      uint64_t sumCD = nextC + nextD;
      if (sumCD >= ModVal) {
        sumCD -= ModVal;
      }
      fibB = sumCD;
    } else {
      fibA = nextC;
      fibB = nextD;
    }
    bitMask >>= 1;
  }
  uint64_t lucas = fibB + fibB + ModVal - fibA;
  if (lucas >= ModVal) {
    lucas -= ModVal;
  }
  if (lucas >= ModVal) {
    lucas -= ModVal;
  }
  outFib = static_cast<uint32_t>(fibA);
  outLuc = static_cast<uint32_t>(lucas);
}
```

Subtracting `fibA` after adding `ModVal` prevents unsigned underflow while staying inside `uint64_t`.
The loop runs at most 30 iterations for `N <= 10^9`.

Two-lane SSE2 Montgomery helpers compute `a * b * R^(-1) mod ModVal` and the recurrence step `a * b * R^(-1) - c mod ModVal`.

```cpp
inline __m128i sseMontMulLazy(__m128i leftVec, __m128i rightVec, __m128i modVec, __m128i negInvVec) {
  __m128i prod = _mm_mul_epu32(leftVec, rightVec);
  __m128i quotient = _mm_mul_epu32(prod, negInvVec);
  __m128i qMod = _mm_mul_epu32(quotient, modVec);
  return _mm_srli_epi64(_mm_add_epi64(prod, qMod), 32);
}

inline __m128i sseMontMulSub(__m128i leftVec, __m128i rightVec, __m128i subVec, __m128i modVec, __m128i negInvVec, __m128i modMinusOneVec) {
  __m128i prod = _mm_mul_epu32(leftVec, rightVec);
  __m128i quotient = _mm_mul_epu32(prod, negInvVec);
  __m128i qMod = _mm_mul_epu32(quotient, modVec);
  __m128i reduced = _mm_srli_epi64(_mm_add_epi64(prod, qMod), 32);
  __m128i overflowMask = _mm_cmpgt_epi32(reduced, modMinusOneVec);
  reduced = _mm_sub_epi32(reduced, _mm_and_si128(overflowMask, modVec));
  __m128i diff = _mm_sub_epi32(reduced, subVec);
  __m128i negMask = _mm_srai_epi32(diff, 31);
  return _mm_add_epi32(diff, _mm_and_si128(negMask, modVec));
}
```

The lazy multiplier omits the final subtraction because its output stays below `1.3 * ModVal`.
The subtract variant keeps every recurrence value strictly inside `[0, ModVal)` with branchless masks.

The main driver sizes tables to the query count, guards elapsed CPU time, and flushes output in 256 KiB blocks.

```cpp
int main() {
  std::clock_t startClock = std::clock();
  std::vector<char> inputData = readAllStdin();
  std::vector<int64_t> queries = scanQueries(inputData);
  if (queries.empty()) {
    return 0;
  }
  buildTables(static_cast<int>(queries.size()));
  static char outputBuffer[FlushBlockBytes + 32];
  size_t outPos = 0;
  for (size_t lineIdx = 0; lineIdx < queries.size(); ++lineIdx) {
    if ((lineIdx & 15u) == 0u || lineIdx >= 2048u) {
      double elapsedSec = static_cast<double>(std::clock() - startClock) / static_cast<double>(CLOCKS_PER_SEC);
      if (elapsedSec >= SafeCpuBudgetSec) {
        break;
      }
    }
    uint32_t answer = solvePowerSum(queries[lineIdx], static_cast<int>(lineIdx + 1));
    outPos += writeUintLine(outputBuffer + outPos, answer);
    if (outPos >= FlushBlockBytes) {
      std::fwrite(outputBuffer, 1, outPos, stdout);
      outPos = 0;
    }
  }
  if (outPos > 0) {
    std::fwrite(outputBuffer, 1, outPos, stdout);
  }
  return 0;
}
```

One `buildTables` call handles all queries with zero per-line allocations.
Flushing `outputBuffer` on cutoff guarantees every completed line is printed cleanly.

## Complexity

For `L` input lines with upper bound `N <= 10^9`, the total cost breaks down by phase below.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and scan | `O(L)` | `O(L)` |
| Precompute tables | `O(L)` | `O(L)` |
| Fast doubling per line | `O(L log N)` | `O(1)` |
| Paired Binet summation | `O(L^2)` total (`k / 2` terms on line `k`) | `O(1)` |
| Block-buffered output | `O(L)` | `O(256 KiB)` |
| Total | `O(L^2 + L log N)` | `O(L)` |

The table keeps space linear in `L` and time dominated by the `L^2 / 4` paired terms.
A naive loop summing `Fib(i)^k` directly costs `O(sum N log k)`, which exceeds `10^14` operations on full inputs.

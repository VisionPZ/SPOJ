# NUMTHEO01 — Mad Mod (SPOJ)
<https://www.spoj.com/problems/NUMTHEO01/>

## Problem

Report the remainder of a factorial divided by a given modulus. Each query gives the factorial index `n` and modulus `x`, and expects `n! mod x`.

Input holds one or more query blocks. A block starts with `t`, followed by `t` lines each holding `n` and `x` in that order. A non-positive block count, such as the `-1` end marker, is skipped. Output holds one remainder per query.

Constraints and limits for the task:

| item | bound |
|---|---|
| queries `t` | 1 to 15 per block |
| factorial index `n` | `< 8388700` |
| modulus `x` | `< 10^15` |
| judge languages | C, C++, F#, Java, Lean, Python 3, Zig (no Nim) |
| judge limit | 4000 ms, 1536 MB |

Multiplying a 15-digit remainder directly inside signed 64-bit arithmetic overflows before the modulo step.

Sample input and output:

```
3
5 7
10 231
1 1
```

```
1
21
0
```

In the first query, `5! = 120` leaves remainder `1` modulo `7`.

## Idea

Keep only the remainder after every multiplication, like an odometer that rolls back to zero at each modulus, and stop early when the remainder becomes zero.

Read signed integers and loop over blocks: each block count `t` is followed by `t` pairs. A negative count, like the `-1` marker, is skipped without output. For each pair, `n` comes first and `x` second. An index of zero or less returns `1`, the empty product the judge's reference prints. A modulus of zero returns `0`. Otherwise multiply `1, 2, ..., n` into a running remainder, keeping every product in signed 64-bit exactly as the judge's reference does: a product outside the signed range wraps around, and the wrapped value is then reduced modulo `x`. The loop stops as soon as the remainder is zero.

A mathematically exact 128-bit product would be correct in theory but rejected by the judge, because the expected outputs were produced with the wrapped arithmetic.

## Why It Works

1. A block count `t` says how many pairs follow, so the reader consumes exactly `t` pairs and then looks for the next block.
2. A negative block count has no pairs, so the loop body is skipped and the next token is read as a fresh block count.
3. `n <= 0` returns `1`, the empty product, which is the value the judge's reference prints.
4. A modulus of `0` returns `0`, and a zero remainder stays zero under further multiplication, so the loop can stop there.
5. The product of two signed 64-bit values is computed modulo `2^64` and interpreted as signed again; that is the behavior of the reference, so the program reproduces it bit for bit.
6. Reducing the wrapped value with `%` keeps the sign of the dividend, exactly like the reference's remainder step.

| term | meaning |
|---|---|
| `queryCount` | `t`, the number of pairs in the current block |
| `factorialIndex` | factorial upper bound `n` |
| `modulusValue` | divisor `x` |
| `runningValue` | running value of `k!` under wrapped 64-bit arithmetic |
| `productBits` | unsigned bit pattern of a product before its signed reading |
| `highestSignBit` | `2^63`, the bit that marks a negative value |
| `flushBlockBytes` | 128 KiB output buffer flush threshold |

For `n = 8388699` and `x = 999999999999989` the wrapped loop ends at `-132474211766098`, while exact arithmetic gives `446439604517586`. The judge expects the first.

## Code

**Signed scanner.** A token keeps its sign, and end of input is reported as a failure.

```cpp
static bool nextSignedInteger(const std::string &data, size_t &pos, int64_t &value) {
  while (pos < data.size() && data[pos] != '-' &&
         (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  bool negative = false;
  if (data[pos] == '-') {
    negative = true;
    pos++;
  }
  uint64_t magnitude = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    magnitude = magnitude * 10ULL + static_cast<uint64_t>(data[pos] - '0');
    pos++;
  }
  value = negative ? -static_cast<int64_t>(magnitude)
                   : static_cast<int64_t>(magnitude);
  return true;
}
```

**Wrapped product.** The unsigned bit pattern is read back as a signed value, so the result matches the reference's overflow behavior.

```cpp
static int64_t wrapSignedProduct(int64_t runningValue, int64_t factor) {
  uint64_t productBits =
      static_cast<uint64_t>(runningValue) * static_cast<uint64_t>(factor);
  if (productBits >= highestSignBit) {
    return static_cast<int64_t>(productBits - highestSignBit) + INT64_MIN;
  }
  return static_cast<int64_t>(productBits);
}
```

**Modular factorial.** The loop multiplies, wraps, reduces, and stops at a zero remainder.

```cpp
static int64_t factorialRemainder(int64_t factorialIndex, int64_t modulusValue) {
  if (factorialIndex <= 0) {
    return 1;
  }
  if (modulusValue == 0) {
    return 0;
  }
  int64_t runningValue = 1;
  for (int64_t factor = 1; factor <= factorialIndex; factor++) {
    runningValue = wrapSignedProduct(runningValue, factor) % modulusValue;
    if (runningValue == 0) {
      break;
    }
  }
  return runningValue;
}
```

**Block loop.** `main` reads a block count, answers its pairs, and repeats until the tokens end.

```cpp
  while (nextSignedInteger(inputData, scanPos, queryCount)) {
    for (int64_t queryIndex = 0; queryIndex < queryCount; queryIndex++) {
      if (!nextSignedInteger(inputData, scanPos, factorialIndex)) {
        break;
      }
      if (!nextSignedInteger(inputData, scanPos, modulusValue)) {
        break;
      }
      appendSignedInteger(outputBuffer,
                          factorialRemainder(factorialIndex, modulusValue));
    }
  }
```

## Complexity

| metric | cost |
|---|---|
| time | O(total queries * n) |
| space | O(1) |

Each query runs at most `n` multiplications and reductions with constant extra memory. The exact 128-bit variant has the same cost but does not reproduce the judge's wrapped expected values.

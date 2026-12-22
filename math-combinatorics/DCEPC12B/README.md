# DCEPC12B — Bits Game (SPOJ)

<https://www.spoj.com/problems/DCEPC12B/>

## Problem

Two players scan a binary string from right to left. On each `1` bit, Pranjali can toggle it or leave it alone. On each `0` bit, Nancy can toggle it or leave it alone. The game ends with a win for Pranjali at the end of a scan if every bit is `0`. Otherwise, a new scan starts from right to left. Pranjali minimizes the scan count, while Nancy tries to force an infinite game or maximize the scan count. At least one scan must happen.

The input starts with `T`, the number of strings. Each of the next `T` lines holds a binary string. For each string, print `WIN m` if Pranjali can force a win in `m` scans, or `INFINITE PLAY` otherwise.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | `1 <= T <= 20` |
| String length | `1 <= L <= 50` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The string length of `50` allows answers up to `2^50`, which exceeds a 32-bit integer.

The sample case:

```
2
1
10
```

```
WIN 1
WIN 2
```

## Idea

The game behaves like a binary countdown clock that counts up to all `1`s and then clears to `0` on the final scan. Under optimal play, Pranjali always wins in exactly `2^L - value(s)` scans, where `L` is the string length and `value(s)` is its binary integer value. Reading each bit as its opposite (`0` becomes `1`, `1` becomes `0`) and adding `1` gives the exact answer in one pass per string. A naive game-tree search visits `2^L` states, which fails completely at `L = 50`. One linear scan computes the answer directly, so `INFINITE PLAY` never occurs.

## Why It Works

Two symmetric single-scan strategies lock the optimal count from both sides.

1. Pranjali sets each `1` bit to `0` if every bit to its right is currently `0`; otherwise she keeps it `1`.
2. If Nancy leaves every `0` as `0`, every bit ends at `0` and Pranjali wins on that scan.
3. Otherwise, let `k` be the rightmost bit that Nancy flips from `0` to `1`. Bits right of `k` end `0`, bit `k` rises from `0` to `1`, and no `1` left of `k` drops. So the binary value strictly rises by at least `1`.
4. Nancy sets each `0` bit to `1` if every bit to its right is currently `0`; otherwise she keeps it `0`.
5. If `s` is not all `1`s, let `k` be the rightmost `0` in `s`. Either Pranjali clears every bit right of `k` and Nancy flips `k` to `1` (raising the value by at most `1`), or Pranjali keeps some bit right of `k` as `1` and Nancy flips no `0` (so the value does not rise above `s`).
6. In both cases the string cannot become all `0`s in one scan, and its value rises by at most `1`.
7. Therefore, from value `v` of length `L`, the optimal scan count is `2^L - v = flip(s) + 1`.

The main terms used in the program:

| Term | Meaning |
|---|---|
| `L` | number of bit characters in the input string (leading zeros count) |
| `value(s)` | unsigned binary integer formed by the bits of `s` |
| `flip(s)` | integer formed after turning each `0` into `1` and each `1` into `0` |
| `kDecimalBase` | base `10^9` used to split the answer into two 32-bit limbs |
| `highPart`, `lowPart` | upper and lower base-`10^9` limbs holding the running answer |

The two-limb representation stays well below `2^31` per arithmetic step on both 32-bit and 64-bit machines.

A script-traced optimal play across the sample and two-bit strings:

```
Start: 1 (length 1, value 1)
  Scan 1: 1 -> 0
Result: WIN 1
Start: 10 (length 2, value 2)
  Scan 1: 10 -> 11
  Scan 2: 11 -> 00
Result: WIN 2
Start: 01 (length 2, value 1)
  Scan 1: 01 -> 10
  Scan 2: 10 -> 11
  Scan 3: 11 -> 00
Result: WIN 3
Start: 00 (length 2, value 0)
  Scan 1: 00 -> 01
  Scan 2: 01 -> 10
  Scan 3: 10 -> 11
  Scan 4: 11 -> 00
Result: WIN 4
```

Every trace matches `2^L - value(s)` and ends with all bits cleared on the exact predicted scan.

## Code

**Bulk input.** Reads the entire standard input stream into one contiguous byte vector.

```cpp
static void readAllInput(std::vector<unsigned char>& inputBytes) {
    unsigned char chunk[kChunkBytes];
    for (;;) {
        const std::size_t bytesRead = std::fread(chunk, 1, kChunkBytes, stdin);
        if (bytesRead == 0) {
            break;
        }
        inputBytes.insert(inputBytes.end(), chunk, chunk + bytesRead);
    }
}
```

The loop runs until `std::fread` hits end of file. It avoids per-line stream overhead and handles missing trailing newlines. Total cost is linear in the input byte count.

**Decimal formatting.** Writes each `WIN m` line into one buffered vector and flushes in 64 KiB blocks.

```cpp
static void appendWinLine(std::vector<char>& outputBuffer,
                          unsigned long highPart,
                          unsigned long lowPart) {
    outputBuffer.push_back('W');
    outputBuffer.push_back('I');
    outputBuffer.push_back('N');
    outputBuffer.push_back(' ');
    if (highPart > 0UL) {
        appendNumber(outputBuffer, highPart);
        appendNineDigits(outputBuffer, lowPart);
    } else {
        appendNumber(outputBuffer, lowPart);
    }
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= kOutputFlushBytes) {
        flushOutput(outputBuffer);
    }
}
```

When `highPart` is nonzero, `appendNineDigits` pads `lowPart` with leading zeros to keep all nine lower digits intact. This avoids losing internal zeros at multiples of `10^9`. Formatting each line costs constant time.

**Core bit pass.** Scans each bit string once, doubles the two-limb complement, and adds `1`.

```cpp
    for (unsigned long caseIndex = 0UL; caseIndex < testCaseCount; ++caseIndex) {
        skipWhitespace(inputBytes, scanPos);
        unsigned long highPart = 0UL;
        unsigned long lowPart = 0UL;
        while (scanPos < totalBytes) {
            const unsigned char byte = inputBytes[scanPos];
            if (byte != '0' && byte != '1') {
                break;
            }
            const unsigned long invertedBit = (byte == '0') ? 1UL : 0UL;
            lowPart = lowPart * 2UL + invertedBit;
            unsigned long carry = 0UL;
            if (lowPart >= kDecimalBase) {
                lowPart -= kDecimalBase;
                carry = 1UL;
            }
            highPart = highPart * 2UL + carry;
            ++scanPos;
        }
        lowPart += 1UL;
        if (lowPart >= kDecimalBase) {
            lowPart -= kDecimalBase;
            highPart += 1UL;
        }
        appendWinLine(outputBuffer, highPart, lowPart);
    }
```

The inner loop reads literal `'0'` and `'1'` bytes, so leading zeros stay significant. Because `lowPart < kDecimalBase` before doubling, `lowPart * 2 + invertedBit` is at most `2 * 10^9 - 1`, which fits in a signed 32-bit integer and carries at most `1`. Cost is one constant-time step per input bit.

## Complexity

The work per phase splits cleanly across input, bit folding, and buffered output.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over `B` input bytes | `O(B)` |
| Core bit pass | one step per bit across all strings | `O(1)` |
| Output write | one block write per 64 KiB | `O(1)` |

Total work is strictly proportional to the size of the input bytes.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(sum of L)` |
| Space | `O(B)` input buffer |

Searching the game tree takes `O(2^L)` time and space, whereas the complement scan finishes in one linear pass.

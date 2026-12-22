# LEGRENDS — Legendre symbol (SPOJ)

https://www.spoj.com/problems/LEGRENDS/

## Problem

For each query pair `(a, p)`, report whether `a` is divisible by `p`, matches a perfect square modulo `p`, or does not. Print `0` when `p` divides `a`, `1` when some integer `x` satisfies `x^2 ≡ a (mod p)`, and `-1` otherwise.

The first line holds the query count `t`. Each of the next `t` lines holds two integers `a` and `p`, where `p` is prime. Print one integer in `{-1, 0, 1}` on each of `t` output lines.

This table lists the input bounds and judge limits from the problem statement.

| Item | Value |
| --- | --- |
| Queries `t` | `t < 100000` |
| Values `a`, `p` | `1 <= a, p <= 1000000`, `p` prime |
| Time limit | `3049 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample shows all three output values, including the even prime `p = 2`.

```text
Input:
4
2 7
5 7
14 7
3 2

Output:
1
-1
0
1
```

Notice that `3` is odd, so `1^2 ≡ 3 (mod 2)` gives `(3/2) = 1`.

## Idea

Evaluate each Legendre symbol (a quadratic-residue sign modulo `p`) like reducing a fraction in Euclid's algorithm, tracking only sign flips. This method applies quadratic reciprocity (a rule that swaps the top and bottom numbers with a known sign change).

Each query runs in `O(log p)` integer steps with zero multiplications. A naive check that tests every square `x^2 mod p` takes `O(p)` steps per query and times out.

This reduction turns large prime queries into short remainder chains using only shifts, bit masks, and remainders.

## Why It Works

1. If `a mod p == 0`, then `p` divides `a`, and the symbol is `0`.
2. If `p == 2` and `a` is odd, then `1^2 ≡ 1 ≡ a (mod 2)`, so the symbol is `1`.
3. The Jacobi symbol (extending Legendre symbols to odd denominators) matches the Legendre symbol for every odd prime `modulus`.
4. Pulling out one factor of `2` from `value` multiplies the sign by `-1` when `modulus mod 8` is `3` or `5`.
5. Once `value` and `modulus` are both odd, swapping them multiplies the sign by `-1` when both leave remainder `3` modulo `4`.
6. Replacing the swapped top number with `modulus mod value` shrinks the pair strictly until `value` reaches `0`, leaving the final answer in `symbol`.

This table summarizes each rule and the exact expression used in code.

| Rule | Mathematical condition | Effect on `symbol` |
| --- | --- | --- |
| Divisible | `value == 0` | Return `0` |
| Even prime | `primeModulus == 2` | Return `1` |
| Factor of `2` | Odd count of factors of `2`, `modulus mod 8` in `{3, 5}` | Negate `symbol` |
| Reciprocity swap | `value mod 4 == 3` and `modulus mod 4 == 3` | Negate `symbol` |
| Modulo shrink | `remainder = modulus mod value` | Swap `(value, modulus)` to `(remainder, value)` |

Every rule depends only on the lowest two or three bits, so no multiplication or overflow occurs.

Here is a worked trace for sample query `(5, 7)` and extra query `(38, 47)`.

| Query | Step | `value` | Odd part | Odd twos | `modulus` | `mod 8` | Sign after 2s | Sign after swap | `remainder` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `(5, 7)` | 1 | `5` | `5` | `0` | `7` | `7` | `1` | `1` | `2` |
| `(5, 7)` | 2 | `2` | `1` | `1` | `5` | `5` | `-1` | `-1` | `0` |
| `(38, 47)` | 1 | `38` | `19` | `1` | `47` | `7` | `1` | `-1` | `9` |
| `(38, 47)` | 2 | `9` | `9` | `0` | `19` | `3` | `-1` | `-1` | `1` |
| `(38, 47)` | 3 | `1` | `1` | `0` | `9` | `1` | `-1` | `-1` | `0` |

Both queries end at `remainder = 0` with final answer `-1`, matching Euler's criterion.

## Code

Each block below is copied verbatim from `solution.nim`.

Constants name the ASCII zero offset, output block size, and initial string capacities.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const initialInputCap = 1 shl 21
const initialLineCap = 64
```

This loop loads all lines into one buffer before parsing so input reading avoids repeated small scans.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(initialInputCap)
  var inputLine = newStringOfCap(initialLineCap)
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  result = inputData
```

The scanner skips any whitespace byte and reads one non-negative integer by index.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var parsed = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsed = parsed * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = parsed
```

Handling `scanPos < dataLen` stops cleanly at end-of-file even without a trailing newline. It skips blank lines, tabs, and extra spaces in `O(digits)` time per integer.

This procedure computes the Legendre symbol with quadratic reciprocity and bit masks.

```nim
proc legendreSymbol(numerator: int, primeModulus: int): int =
  var value = numerator mod primeModulus
  if value == 0:
    return 0
  if primeModulus == 2:
    return 1
  var modulus = primeModulus
  var symbol = 1
  while value != 0:
    var twoPowerOdd = 0
    while (value and 1) == 0:
      value = value shr 1
      twoPowerOdd = twoPowerOdd xor 1
    if twoPowerOdd == 1:
      let modEight = modulus and 7
      if modEight == 3 or modEight == 5:
        symbol = -symbol
    if (value and 3) == 3 and (modulus and 3) == 3:
      symbol = -symbol
    let remainder = modulus mod value
    modulus = value
    value = remainder
  result = symbol
```

The early `value == 0` return catches divisible pairs, and the `primeModulus == 2` return matches the problem's even-prime rule. The inner loop strips powers of two, and `twoPowerOdd` toggles parity without counting total shifts. The main loop executes at most `O(log primeModulus)` iterations.

The driver parses every query, appends the literal output line, and flushes in `256 KiB` blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCaseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)
  for caseIndex in 0 ..< testCaseCount:
    let numerator = nextInt(inputData, scanPos)
    let primeModulus = nextInt(inputData, scanPos)
    let symbol = legendreSymbol(numerator, primeModulus)
    if symbol > 0:
      outputBuffer.add "1\n"
    elif symbol < 0:
      outputBuffer.add "-1\n"
    else:
      outputBuffer.add "0\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Reusing `outputBuffer` with `setLen 0` caps output memory at one block and avoids per-line writes. The final check writes any leftover bytes after the loop finishes.

## Complexity

Let `t` be the query count, `P` be the maximum value of `p`, and `B` be the total input byte count.

This table breaks down time and space across each phase of the program.

| Phase | Time | Space |
| --- | --- | --- |
| Read all input | `O(B)` | `O(B)` |
| Scan integers | `O(B)` | `O(1)` |
| Legendre queries | `O(t log P)` | `O(1)` |
| Buffered output | `O(t)` | `O(flushBlockBytes)` |
| Total | `O(B + t log P)` | `O(B + flushBlockBytes)` |

By contrast, testing squares up to `p` takes `O(t * P)` time, which is orders of magnitude slower when `p` nears `10^6`.

Overall cost stays linear in input bytes plus logarithmic work per query.

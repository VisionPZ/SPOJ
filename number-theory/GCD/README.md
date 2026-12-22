# GCD - Greatest Common Divisor (SPOJ)

https://www.spoj.com/problems/GCD/

## Problem

Each input line holds one positive integer `N` written in base 10.
Compute the greatest common divisor (GCD) of all integers formed by permuting the digits of `N`.
Leading zeros are allowed in each permutation.

Input contains one integer `N` per line until end of file.
Output prints one GCD per line in the same order.

The table below lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Number range | `0 < N < 10^250` |
| Input format | One integer per line until EOF |
| Time limit | 1000 ms |
| Source limit | 2000 bytes |
| Memory limit | 1536 MB |

Each input value fits in 250 decimal digits.

Sample input:

```
21
3
```

Sample output:

```
3
3
```

## Idea

The answer acts like checking a row of identical coins against a bag of mixed coins.
When every digit of `N` matches, only one arrangement exists, so the answer is `N`.
Otherwise, the answer equals `gcd(N, 9 * d)`, where `d` is the GCD of all digit differences.

This reduces a 250-digit permutation problem to a single digit scan and a remainder below 81.
Listing every permutation fails because a 250-digit number can have up to `250!` arrangements.

## Why It Works

1. Keep all digits of the input token, including leading zeros, because they belong to the permutation multiset.
2. Let `d` be the GCD of `|digit - firstDigit|` across every distinct digit in `N`.
3. If `d == 0`, every digit is equal, so output `0` for all-zero tokens or `N` otherwise.
4. If `d > 0`, pick any permutation `P` of `N`.
   The difference `P - N` is a sum of `(p_r - d_r) * (10^r - 1)` because the digit sums match.
   Each term is divisible by both `d` and `9`, so `9 * d` divides `P - N`.
5. Therefore `gcd(N, 9 * d)` divides every permutation `P`.
6. Conversely, swapping any digit with `firstDigit` in the last two places is legal because leading zeros are allowed.
   That swap changes the number by `9 * |digit - firstDigit|`, so the true GCD divides `9 * d` and `N`.
7. Since `1 <= d <= 9`, the modulus `9 * d` is at most `81`.
   The answer is `gcd(N mod (9 * d), 9 * d)`, which is always between `1` and `81`.
8. Using the digit sum fails for factors outside 9.
   For `13`, the digit sum `4` gives `gcd(4, 18) = 2`, while `gcd(13, 18) = 1`.

The table below defines the main variables in the program.

| Name | Meaning |
| --- | --- |
| `digitBuf` | Decimal digits of the current input token, including leading zeros |
| `seenMask` | 10-bit mask marking digits already seen in `digitBuf` |
| `digitDiff` | Running GCD of `abs(digitVal - firstDigit)` |
| `modulus` | `9 * digitDiff`, bounded between `9` and `81` |
| `ChunkBytes` | Read chunk size and output flush threshold (`1 shl 18`) |

Each variable holds one small value or one reusable buffer.

The table below traces five inputs using the formula.

| `N` | Distinct digits | `digitDiff` | `modulus` | `N mod modulus` | Answer |
| --- | --- | --- | --- | --- | --- |
| `3` | `3` | `0` | none | none | `3` |
| `21` | `1, 2` | `1` | `9` | `3` | `3` |
| `13` | `1, 3` | `2` | `18` | `13` | `1` |
| `369369369` | `3, 6, 9` | `3` | `27` | `0` | `27` |
| `9999999990` | `0, 9` | `9` | `81` | `0` | `81` |

Every non-equal case finishes with a two-digit remainder GCD.

## Code

Iterative Euclidean algorithm for small integers:

```nim
proc gcd(first, second: int): int =
  var leftVal = first
  var rightVal = second
  while rightVal != 0:
    let nextRem = leftVal mod rightVal
    leftVal = rightVal
    rightVal = nextRem
  result = leftVal
```

It runs in `O(log(min(first, second)))` steps and handles `leftVal == 0` by returning `rightVal`.

Computing `digitDiff` with a 10-bit mask and emitting the answer:

```nim
proc emitAnswer() =
  if digitBuf.len == 0:
    return
  let firstDigit = ord(digitBuf[0]) - ZeroCode
  var digitDiff = 0
  var seenMask = 1 shl firstDigit
  for idx in 1..<digitBuf.len:
    let digitVal = ord(digitBuf[idx]) - ZeroCode
    let bit = 1 shl digitVal
    if (seenMask and bit) == 0:
      seenMask = seenMask or bit
      digitDiff = gcd(digitDiff, abs(digitVal - firstDigit))
  if digitDiff == 0:
    if digitBuf[0] == '0':
      outputBuf.add('0')
    else:
      outputBuf.add(digitBuf)
  else:
    let modulus = 9 * digitDiff
    var remainder = 0
    for idx in 0..<digitBuf.len:
      remainder = (remainder * 10 + (ord(digitBuf[idx]) - ZeroCode)) mod modulus
    let answer = gcd(remainder, modulus)
    if answer >= 10:
      outputBuf.add(char(ZeroCode + answer div 10))
    outputBuf.add(char(ZeroCode + answer mod 10))
  outputBuf.add('\n')
  digitBuf.setLen(0)
  if outputBuf.len >= ChunkBytes:
    flushOut()
```

The mask skips repeat digits, so `gcd` runs at most 9 times inside the first loop.
The second loop keeps `remainder` below `81`, so `remainder * 10 + digitVal` stays below `810`.
Because `answer` is between `1` and `81`, direct digit writes avoid string allocation.

Streaming bulk input scan across chunk boundaries:

```nim
var readLen = stdin.readBuffer(addr inputChunk[0], ChunkBytes)
while readLen > 0:
  for idx in 0..<readLen:
    let ch = inputChunk[idx]
    if ch >= '0' and ch <= '9':
      digitBuf.add(ch)
    else:
      emitAnswer()
  readLen = stdin.readBuffer(addr inputChunk[0], ChunkBytes)
emitAnswer()
flushOut()
```

Keeping leading `'0'` characters in `digitBuf` preserves zero digits in tokens like `022`.
The final `emitAnswer()` handles input that ends without a trailing newline.

## Complexity

Let `L` be the digit count of one number (`L <= 250`) and `T` be the number of lines.

The table below shows the cost of each phase.

| Phase | Time | Extra space |
| --- | --- | --- |
| Read chunk and collect digits | `O(L)` per number | `O(ChunkBytes + L)` |
| Find `digitDiff` with 10-bit mask | `O(L)` per number | `O(1)` |
| Compute `N mod (9 * digitDiff)` | `O(L)` per number | `O(1)` |
| Print answer and flush blocks | `O(L)` worst, `O(1)` when `digitDiff > 0` | `O(ChunkBytes)` |
| Total | `O(T * L)` | `O(ChunkBytes + L)` |

Total work grows linearly with input size and uses constant extra memory beyond the I/O buffers.
Listing permutations costs `O(L! * L)` per number, which is impossible at `L = 250`.

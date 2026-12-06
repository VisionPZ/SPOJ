# PB — Parking Bay (SPOJ)

<https://www.spoj.com/problems/PB/>

## Problem

Count how many sequences of preferred parking slots let every rebel dock.

n rebels arrive one at a time. Each rebel picks a preferred slot Pi between 1 and n. If that slot is free, they park there. If it is taken, they take the next free slot (the one with the smallest number larger than Pi). If no free slot exists after Pi, they leave the parking bay. Count the sequences Pi such that every rebel finds a spot.

Input: t, then t lines of n. Output: Ai % 10007 for each case, one per line.

| item | bound |
|---|---|
| test cases t | at most 20 |
| n | 1 ≤ n ≤ 1 000 000 |
| modulus | 10007 (prime) |
| judge limits | 2 s, unknown MB |

Sample in, sample out:

```
2
1
2
```

```
1
3
```

The three sequences for n=2 are 11, 12 and 21.

## Idea

A sequence of preferred slots is a parking function, and the number of parking functions of length n is exactly (n+1)^(n-1).

Think of the parking lot as a circle with n+1 spots, but one extra mythical spot that nobody prefers. A standard combinatorial proof shows that exactly (n+1)^(n-1) distinct preference sequences make everyone park.

Since the modulus 10007 is prime, use Fermat's little theorem to shrink the exponent before computing the power: (n+1)^(n-1) mod 10007 reduces to (n+1)^((n-1) mod 10006) mod 10007, except when 10007 divides (n+1).

## Why It Works

A parking function of length n is a sequence (a1, ..., an) of integers in [1, n] such that after sorting, the k-th smallest value is at most k. The count of such sequences is (n+1)^(n-1).

The canonical proof: imagine n+1 spots on a circle including one extra "starting" spot (spot 0). Each of the n cars picks one of the n+1 spots uniformly (hence (n+1)^n total sequences). Rotate the circle so the extra spot ends up in the right place. Exactly 1 out of every (n+1) rotations leaves the extra spot empty, giving (n+1)^(n-1) valid sequences.

| Term | Meaning |
|---|---|
| n | number of rebels and number of slots |
| Pi | preferred slot of rebel i (1 ≤ Pi ≤ n) |
| (n+1)^(n-1) | number of parking functions of length n |
| 10007 | the modulus (prime) |
| 10006 | Euler's totient φ(10007) = 10007 - 1 |

Worked example for n = 2:

| Pi sequence | Sorted | Condition | Parks? |
|---|---|---|---|
| 1, 1 | 1, 1 | 1 ≤ 1, 1 ≤ 2 | all park |
| 1, 2 | 1, 2 | 1 ≤ 1, 2 ≤ 2 | all park |
| 2, 1 | 1, 2 | 1 ≤ 1, 2 ≤ 2 | all park |
| 2, 2 | 2, 2 | 2 ≤ 1 fails | leaves |

Only 3 out of 4 sequences work. (2+1)^(2-1) = 3^1 = 3, matching.

When (n+1) is a multiple of 10007, the answer is 0 because every power of a multiple of 10007 is 0 mod 10007.

## Code

```
import math

const moduloValue = 10007
const exponentModulus = moduloValue - 1
const flushBlockBytes = 1 shl 17
```

Constants: the prime modulus, Euler's totient for exponent reduction, and the output buffer flush size.

```
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Read all input into one string, preserving newlines as case separators.

```
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value
```

Hand-written integer scanner walks the buffer by index, avoiding allocation per token.

```
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Block output: buffer accumulates output lines and flushes in 128 KiB chunks.

```
proc modPow(baseValue, exponentValue, modulusValue: int): int =
  var resultValue = 1
  var reducedBase = baseValue mod modulusValue
  var remaining = exponentValue
  while remaining > 0:
    if (remaining and 1) != 0:
      resultValue = (resultValue * reducedBase) mod modulusValue
    reducedBase = (reducedBase * reducedBase) mod modulusValue
    remaining = remaining shr 1
  return resultValue
```

Binary exponentiation: square the base, multiply into the result when the current bit is 1. O(log exponent) multiplications of tiny (fits in int) integers.

```
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let nValue = nextInt(inputData, scanPos)
  let baseValue = nValue + 1
  let reducedBase = baseValue mod moduloValue
  var answer = 0
  if reducedBase == 0:
    answer = 0
  else:
    let reducedExponent = (nValue - 1) mod exponentModulus
    answer = modPow(reducedBase, reducedExponent, moduloValue)
  appendOutput($answer)
  appendOutput("\n")

stdout.write outputBuffer
```

Per case: compute (n+1) mod 10007, reduce exponent modulo 10006, then raise to power. When (n+1) is a multiple of 10007, answer is 0 directly. Flush remaining buffer at the end.

## Complexity

| Phase | Time | Space |
|---|---|---|
| input read | O(N) | O(N) for one buffer |
| per-case work | O(log MOD) ≈ 14 multiplications | O(1) |
| output | O(t) ≈ 20 lines | O(flushBlockBytes) |
| total | O(N + t log MOD) | O(N) input buffer, small |

Each case runs binary exponentiation with at most 14 multiplications (log_2 10006 ≈ 14). The naive approach of computing (n+1)^(n-1) by repeated multiplication would need up to 10^6 steps per case, which is 50× more work even for modest n.
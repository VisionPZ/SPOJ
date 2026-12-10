# KMSL4B — Roots of polynomial (SPOJ)

<https://www.spoj.com/problems/KMSL4B/>

## Problem

Decide whether every root of a real polynomial lies strictly inside the unit circle. Print 1 when all roots satisfy |z| < 1, and 0 otherwise.

Input starts with the number of polynomials. Each case gives its degree, then one line of coefficients p0 through p degree. Output one digit per case.

| Item | Bound |
|---|---|
| Degree | at most 20 |
| Coefficients | decimal numbers |
| Judge limit | 0.632 s, 1536 MB |

The small degree keeps a quadratic number of operations per case; the tight limit demands direct token parsing.

The sample from the statement:

```
2
2
1 2 1
2
0.5 1 1
```

```
0
1
```

## Idea

Fold the polynomial against its mirror image, then discard one degree at a time. The fold exposes a bad root as soon as the constant term reaches the leading term.

The algorithm is the Schur-Cohn recursion. For a polynomial of degree k, one step builds a polynomial of degree k − 1 from the coefficients and their reversed copies. Each step costs O(k) operations, so a case costs O(k²), at most 400 operations.

Searching for roots numerically would need an eigenvalue solver and a tolerance choice. The recursion uses only arithmetic on the given coefficients.

Each step either rejects the polynomial or shrinks it, so the verdict is exact for the input decimals.

## Why It Works

1. The mirror of f(z) = a0 + a1 z + ... + an z^n has coefficient a(n−j) at z^j. For real coefficients this is the reversed list.
2. When |a0| ≥ |an|, a root lies on or outside the unit circle, so the answer is 0.
3. Otherwise g(z) = (an f(z) − a0 f*(z)) / z has degree n − 1 and the same root-location verdict. Its leading coefficient is an² − a0², which is positive, so the degree drops by one each step.

The terms of one Schur step:

| Term | Meaning |
|---|---|
| `leadingValue` | coefficient of the highest power, an |
| `constantValue` | coefficient p0 |
| `reduced` | coefficient list of the smaller polynomial |
| `currentDegree` | degree still under test |

The loop stops at degree zero, where there are no roots to reject.

A generated trace of the second sample case:

```
start:  p = [0.5, 1, 1], degree 2
step 1: 0.5 < 1, reduced = [0.5, 0.75]
step 2: 0.5 < 0.75, reduced = [0.3125]
degree 0 reached, output 1
```

For the first sample case, p = [1, 2, 1], the constant equals the leading coefficient at once. The program outputs 0.

## Code

**Reader and recursion.** Tokens are scanned by hand, then reduced degree by degree.

```nim
import strutils

const flushBlockBytes = 1 shl 18

proc nextToken(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos = scanPos + 1
  return inputData.substr(tokenStart, scanPos - 1)

proc allRootsInside(coefficients: seq[float64], degree: int): bool =
  var current = coefficients
  var currentDegree = degree
  while currentDegree > 0:
    if abs(current[0]) >= abs(current[currentDegree]):
      return false
    var reduced = newSeq[float64](currentDegree)
    let leadingValue = current[currentDegree]
    let constantValue = current[0]
    for coefficientIndex in 1 .. currentDegree:
      reduced[coefficientIndex - 1] = leadingValue * current[coefficientIndex] - constantValue * current[currentDegree - coefficientIndex]
    current = reduced
    currentDegree = currentDegree - 1
  return true
```

The inequality is strict, so a root on the circle fails. `abs` compares magnitudes. Each pass allocates one smaller list.

**Driver.** One input buffer feeds all cases; output leaves in blocks.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = parseInt(nextToken(inputData, scanPos))
var outputBuffer = ""
for caseIndex in 0 ..< caseCount:
  let degree = parseInt(nextToken(inputData, scanPos))
  var coefficients = newSeq[float64](degree + 1)
  for coefficientIndex in 0 .. degree:
    coefficients[coefficientIndex] = parseFloat(nextToken(inputData, scanPos))
  if allRootsInside(coefficients, degree):
    outputBuffer.add '1'
  else:
    outputBuffer.add '0'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

`parseFloat` reads both integers and decimals. Each case contributes one byte and one newline.

## Complexity

The recursion is the only meaningful work; input and output are linear in the file size.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over stdin | input bytes |
| One Schur step | O(currentDegree) | one smaller list |
| One case | O(degree²) | O(degree) |
| Output | one append per case | 256 KiB block |

The degree cap of 20 makes the per-case cost at most 400 operations.

The asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(k²) per polynomial, plus input and output |
| Space | O(k) per polynomial |

A numerical root search would iterate an eigenvalue solver for every case and still need a boundary tolerance.

# MINCOUNT — Move To Invert (SPOJ)

<https://www.spoj.com/problems/MINCOUNT/>

## Problem

A triangle of coins of height h has h coins at its base and one coin at its top. The task is to turn the triangle upside down by moving the fewest coins.

Input starts with the test count N. Each test gives a single integer h, the height of the coin triangle. Print one integer per test, the minimum number of coins that must be moved.

| item | bound |
|---|---|
| test count N | not given |
| height h | 0 to under 10^10 |
| output | fits in 64-bit unsigned |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
1
3
```

Sample output:

```
2
```

## Idea

Think of a triangle as rows of coins stacked like a pyramid. Inverting it is like cutting off the three corners and swapping their places. Only the coins in the three corner regions need to move; the rest stay put. The number of coins that never move is the number in a smaller triangle that fits three times inside the original, and the answer is the total minus that count. Each corner holds one sixth of the total coins, so the answer is the total divided by three, rounded down.

The total number of coins in a triangle of height h is h times (h plus 1) over 2. Dividing that total by 3 and dropping the remainder gives the answer in one formula. A naive simulation would build and compare two triangles of coins for every test case, which is slow for h up to 10^10.

## Why It Works

1. A triangle of height h holds T = h * (h + 1) / 2 coins.
2. When the triangle is turned upside down, the intersection of the upright and inverted positions forms three smaller triangles, each of height h/3 when h is divisible by 3.
3. For any h, exactly T / 3 of the coins are already in the correct position, rounded down because the intersection is three symmetric regions.
4. The remaining T - T / 3 coins must move to new positions.
5. The coins that stay are in three equal groups, one in each corner of the original triangle.

| term | meaning |
|---|---|
| `total` | total coins in the upright triangle |
| `height` | the number of coins along one edge |
| `answer` | smallest number of coins that must be moved |

A worked trace from `gen.py`:

```
height 4, total = 10
answer = 10 / 3 = 3
```

A triangle of height 4 has 10 coins. Three coins move to turn it upside down.

## Code

**Input and scanner.** The whole input is read once and parsed by hand.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextUint64(data: string, pos: var int): uint64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: uint64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + uint64(data[pos]) - uint64(firstDigitValue)
    pos += 1
  return value

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

The `nextUint64` scanner returns 64-bit unsigned values, enough for h up to 10^10.
The `nextInt` scanner reads the small case count.
Both skip all non-digit separators.

**Formula.** The answer is total over 3, computed without overflow.

```nim
proc minCount(h: uint64): uint64 =
  let a = if h mod 2 == 0: h div 2 else: h
  let b = if h mod 2 == 0: h + 1 else: (h + 1) div 2
  let aMod3 = a mod 3
  result = (a div 3) * b + (aMod3 * b) div 3
```

The product h times (h plus 1) can overflow 64 bits for large h.
Splitting by 2 first keeps every sub-product inside the 64-bit range.
The term (aMod3 times b) is always divisible by 3 when a is not.

**Buffered output.** Results collect in one string before a block flush.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..caseCount-1:
  let height = nextUint64(inputData, scanPos)
  appendOutput($minCount(height))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Each test appends one line.
Large batches flush when the buffer fills.
One final write clears the remaining text.

## Complexity

Each test reads one integer and writes one integer.

| phase | time | space |
|---|---|---|
| input read | one pass over all characters | one input string |
| formula | one step per test | no per-case allocation |
| output | one line per test | block buffer |

| measure | Big O |
|---|---|
| time | O(N) for N tests |
| space | O(input size) |

The naive approach of placing coins into a 2D grid and comparing positions would take O(h^2) time and run far past the judge limit. The formula gives the answer in constant time per test.
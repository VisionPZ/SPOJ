# COLORCAT — Magical colorful cats (easy) (SPOJ)

<https://www.spoj.com/problems/COLORCAT/>

## Problem

Cats sit in a circle, and each step makes neighboring pairs talk in order around the ring. A pair with different colors both become the third color; a pair with equal colors stays unchanged. Report all colors after k steps.

Input gives n and k, then a string of n color letters. Output one string of n letters in the final order.

| item | bound |
|---|---|
| cats n | 1 to 20000 |
| steps k | 1 to 30000 |
| judge limit | 1000 ms, 1536 MB |

The product n times k reaches 600 million pair updates.

Sample input:

```
3 1
GRR
```

Sample output:

```
RGR
```

Cats 1 and 2 become W, then cats 2 and 3 become G, then cats 3 and 1 become R.

## Idea

The sweep works like a running tally on a receipt: negate every second cat, and each step becomes one prefix sum.

Number the colors 0, 1 and 2, and store cat i with a sign flip on odd positions. Cat i's next signed value is then the running total up to i plus the first cat's value. The two end cats both take the closing value of the wrap pair. One prefix sum costs one add per cat, while the old table lookup paid one dependent load per pair.

The main terms:

| term | meaning |
|---|---|
| `state` | signed color of each cat |
| `runningSum` | unreduced prefix sum of the signed colors |
| `firstColor` | signed color of cat 1, added to every interior total |
| `secondColor` | signed color of cat 2, used by the closing pair |
| `tailSign` | +1 for odd n, -1 for even n, the wrap sign |
| `finalColor` | signed closing color shared by both end cats |
| `resultText` | final string of color letters |

Keeping `runningSum` unreduced removes a modulo from the add chain, and one division by three per output recovers the color. The hot loop runs four cats per unrolled pass.

## Why It Works

1. Map W, R and G to 0, 1 and 2. A pair becomes minus the sum modulo 3. Equal colors also obey this rule, because twice x is minus x modulo 3.
2. The value carried by pair i obeys `z[i] = -(z[i-1] + a[i+1])`, starting from `z[0] = -(a[0]+a[1])`.
3. Set `u[i] = (-1)^i * a[i]` and let `U[m]` be the prefix sum of u. Induction on i gives `z[i] = (-1)^i * (u[0] + U[i+1])`.
4. Cat i's next signed value is therefore `u[0] + U[i+1]`, a plain prefix sum plus one constant.
5. Both end cats take the closing value `f = u[0] - u[1] + s*(u[0] + U[n-1])`, where `s = (-1)^(n-1)`. The last cat's signed value is `s*f`.
6. The loop keeps the sum unreduced. For every sum below 65536, `(sum * 43691) >> 17` equals `sum div 3`, so the color is one multiply and one shift away.

A script trace of the first sample:

```
colors:      G R R
a:           2 1 1
u:           2 2 1
U:           2 1 2
interior:    u'[1] = u[0] + U[2] = 2 + 2 = 1
closing:     f = u[0] - u[1] + (u[0] + U[2]) = 2 - 2 + 4 = 1
signed u':   1 1 1
colors out:  R G R
```

The signed total turns each cat into one add, and the closing formula patches the two ends.

## Code

**Input and scanner.** The whole stream is read once, then parsed by index.

```nim
const flushBlockBytes = 1 shl 17
const divideByThreeMagic = 43691

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or data[pos] == '\r' or data[pos] == '\t'):
    pos += 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner and the color reader share one buffer position, and the output helper flushes whole blocks instead of single letters.

**Signed color parsing.** Each letter becomes a small code, negated on odd positions.

```nim
let catCount = nextInt(inputData, scanPos)
let stepCount = nextInt(inputData, scanPos)
var state = newSeq[uint8](catCount)
for catIndex in 0 .. catCount - 1:
  skipSpace(inputData, scanPos)
  var value = 0
  if scanPos < inputData.len:
    let symbol = inputData[scanPos]
    scanPos += 1
    if symbol == 'R':
      value = 1
    elif symbol == 'G':
      value = 2
  if (catIndex and 1) == 1:
    value = (3 - value) mod 3
  state[catIndex] = uint8(value)
```

The sign flip is the change of variable that turns the sweep into a prefix sum, and it costs one modulo per cat at parse time.

**Step loop.** Every pass advances the running sum once per cat.

```nim
if catCount > 2:
  let tailSign = if (catCount and 1) == 1: 1 else: 2
  for stepIndex in 0 .. stepCount - 1:
    let firstColor = int(state[0])
    let secondColor = int(state[1])
    var runningSum = 2 * firstColor + secondColor
    var pairIndex = 2
    while pairIndex + 3 <= catCount - 1:
      runningSum += int(state[pairIndex])
      var quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex - 1] = uint8(runningSum - quotient * 3)
      runningSum += int(state[pairIndex + 1])
      quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex] = uint8(runningSum - quotient * 3)
      runningSum += int(state[pairIndex + 2])
      quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex + 1] = uint8(runningSum - quotient * 3)
      runningSum += int(state[pairIndex + 3])
      quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex + 2] = uint8(runningSum - quotient * 3)
      pairIndex += 4
    while pairIndex <= catCount - 1:
      runningSum += int(state[pairIndex])
      let quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex - 1] = uint8(runningSum - quotient * 3)
      pairIndex += 1
    let head = runningSum * tailSign
    let finalColor = (head + firstColor - secondColor) mod 3
    state[0] = uint8((finalColor + 3) mod 3)
    state[catCount - 1] = uint8((tailSign * finalColor + 6) mod 3)
elif catCount == 2 and stepCount > 0:
  let pairColor = (3 - (int(state[0]) - int(state[1]) + 3) mod 3) mod 3
  state[0] = uint8(pairColor)
  state[1] = uint8((3 - pairColor) mod 3)
```

The first two signed colors seed the sum, so the interior needs one add per cat. The loop writes behind the read position, which keeps the update in place. The wrap pair shares one closing color between the two ends.

**Output.** Signed values are flipped back and mapped to letters.

```nim
const colorLetters = "WRG"
var resultText = newString(catCount)
for catIndex in 0 .. catCount - 1:
  var value = int(state[catIndex])
  if (catIndex and 1) == 1:
    value = (3 - value) mod 3
  resultText[catIndex] = colorLetters[value]
appendOutput(resultText)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

One string holds the answer, and one block write ends the program.

## Complexity

The simulation visits every cat in every step.

| phase | time | space |
|---|---|---|
| input read | one pass over the color string | one input string |
| one step | one pass over n cats | one byte per cat |
| simulation | k passes | the color array |
| output | one string of n letters | block buffer |

| measure | Big O |
|---|---|
| time | O(n * k) |
| space | O(n) |

The table-lookup form performed one dependent load per pair. The running-sum form replaces that load with one add, and the largest input runs 600 million adds in a tight loop.

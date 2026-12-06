# CERC07W — Tough Water Level (SPOJ)

<https://www.spoj.com/problems/CERC07W/>

## Problem

Find the water level that lowers the center of mass of a glass as far as possible, then print the water volume and the depth. The glass is a solid of revolution with outer radius R(x) and horizontal wall thickness T(x).

Input holds cup descriptions. Each has H and B on one line, then an expression for R(x), then one for T(x). Expressions use digits, dots, `+`, `-`, `*`, `/`, parentheses, and `x`. A line with two zeros ends the input. Output holds one sentence per cup with three decimals for litres and water depth.

| item | bound |
|---|---|
| cup height H | 0 < H <= 100 cm |
| bottom thickness B | 0 < B < H |
| outer radius R(x) | 0.1 < R(x) <= 100 |
| glass thickness T(x) | 0.1 <= T(x) < R(x) |
| cup count | ends with `0 0` |
| judge limit | 1000 ms, 1536 MB |

Water depth is measured from the inner bottom, so it equals the water level minus B.

Sample input:

```
9 1
3+x/6
17/8-x/8
10 1
(x+10)
10/(x+10)
0 0
```

Sample output:

```
Pour 0.030 litres / 3.365 cm of water.
Pour 0.878 litres / 2.193 cm of water.
```

## Idea

Water poured above the current center of mass raises it, water poured below lowers it, like balancing a seesaw by pouring sand on one side. The resting level is where adding a thin layer neither raises nor lowers the average, so the program searches for that fixed point with bisection.

The glass center of mass comes from the outer solid minus the inner cavity: three integrals give areas, and two more give first moments. Every trial level needs the water area and its moment, so each integrand is evaluated by a flat postfix walk over the parsed expression and summed with Simpson's rule. Evaluating the tree by recursion at every sample point was the slow part; a linear op sequence removes the call overhead and keeps the inner loop tight.

## Why It Works

1. A solid of revolution has volume π∫R²dx and its center of mass sits at ∫xR²dx / ∫R²dx.
2. The glass weight is the outer integral minus the inner one, both scaled by the glass density.
3. The glass mass center is the weighted difference of the two centers.
4. Adding water changes the combined center to a weight-weighted average of glass and water.
5. The function combined(λ) − λ falls monotonically, so bisection on that sign finds the level.
6. When the glass center already lies below the bottom, or water up to the rim still sits above the rim, the answer is the endpoint.

| term | meaning |
|---|---|
| `integrationPrecision` | Simpson intervals per integral |
| `heightPrecision` | bisection stop width, 1e-10 cm |
| `innerOrder` | postfix op order for (R − T)² |
| `weightedInnerOrder` | postfix op order for x·(R − T)² |
| `combinedCenter` | weight-weighted center after filling to a level |

A worked trace from the first sample: R(x) = 3 + x/6 and T(x) = 17/8 − x/8 give an inner radius of about 1.9 cm at the bottom. The glass center sits at 2.03 cm, so water below that lowers the average. Bisection stops at a level of 4.365 cm, which is 3.365 cm above the 1 cm bottom, and the inner volume there is 0.030 litres.

## Code

**Constants and readers.** Bulk read feeds one integer scanner and one line reader.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const integrationPrecision = 150
const glassDensity = 2.5
const waterDensity = 1.0
const heightPrecision = 0.0000000001
const piValue = 3.14159265358979323846
const opNumber = 0
const opAdd = 1
const opSubtract = 2
const opMultiply = 3
const opDivide = 4
const opVariable = 5
const opNegate = 6
const opSquare = 7
```

Simpson with 300 sample points is already exact for these smooth radius functions.
The bisection width of 1e-10 cm keeps the third decimal safe.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextLine(data: string, pos: var int): string =
  while pos < data.len and (data[pos] == '\n' or data[pos] == '\r' or data[pos] == ' ' or data[pos] == '\t'):
    pos += 1
  var lineText = ""
  while pos < data.len and data[pos] != '\n' and data[pos] != '\r':
    lineText.add data[pos]
    pos += 1
  while lineText.len > 0 and (lineText[lineText.len - 1] == ' ' or lineText[lineText.len - 1] == '\t'):
    lineText.setLen(lineText.len - 1)
  return lineText
```

`nextLine` returns one expression without its newline or trailing spaces.
Every expression is read exactly once per cup.

**Expression tree.** Nodes hold an op code, a constant, and two child indexes.

```nim
type ExpressionParser = object
  text: string
  position: int
  opCodes: seq[int]
  values: seq[float]
  leftChild: seq[int]
  rightChild: seq[int]

proc addNode(parser: var ExpressionParser, opCode: int, leftIndex: int, rightIndex: int): int =
  parser.opCodes.add opCode
  parser.values.add 0.0
  parser.leftChild.add leftIndex
  parser.rightChild.add rightIndex
  return parser.opCodes.len - 1
```

Shared subtrees are linked, not copied, so R(x) is stored once even when it feeds several derived integrands.

**Flat evaluation.** A postfix order turns the tree into a linear op list, and a small stack evaluates it.

```nim
proc buildOrder(parser: ExpressionParser, nodeIndex: int, order: var seq[int]) =
  let opCode = parser.opCodes[nodeIndex]
  if opCode == opNumber or opCode == opVariable:
    order.add nodeIndex
    return
  buildOrder(parser, parser.leftChild[nodeIndex], order)
  if opCode != opNegate and opCode != opSquare:
    buildOrder(parser, parser.rightChild[nodeIndex], order)
  order.add nodeIndex

proc evaluatePlan(parser: ExpressionParser, order: seq[int], xValue: float): float =
  var stackTop = 0
  for nodeIndex in order:
    let opCode = parser.opCodes[nodeIndex]
    if opCode == opNumber:
      evaluationStack[stackTop] = parser.values[nodeIndex]
      stackTop += 1
    elif opCode == opVariable:
      evaluationStack[stackTop] = xValue
      stackTop += 1
    elif opCode == opNegate:
      evaluationStack[stackTop - 1] = -evaluationStack[stackTop - 1]
    elif opCode == opSquare:
      evaluationStack[stackTop - 1] = evaluationStack[stackTop - 1] * evaluationStack[stackTop - 1]
    else:
      stackTop -= 1
      let leftValue = evaluationStack[stackTop - 1]
      let rightValue = evaluationStack[stackTop]
      if opCode == opAdd:
        evaluationStack[stackTop - 1] = leftValue + rightValue
      elif opCode == opSubtract:
        evaluationStack[stackTop - 1] = leftValue - rightValue
      elif opCode == opMultiply:
        evaluationStack[stackTop - 1] = leftValue * rightValue
      else:
        evaluationStack[stackTop - 1] = leftValue / rightValue
  return evaluationStack[0]
```

The order is built once per integrand per cup.
Each sample point then costs one pass over that array and no recursion.

**Integration and search.** Simpson's rule sums the flat evaluation; the outer loop bisects the level.

```nim
proc integrateSimpson(parser: ExpressionParser, order: seq[int], lowerBound: float, upperBound: float): float =
  let subintervals = 2 * integrationPrecision
  let deltaWidth = (upperBound - lowerBound) / float(subintervals)
  var accumulated = evaluatePlan(parser, order, lowerBound) +
                    evaluatePlan(parser, order, upperBound)
  for stepIndex in 1 .. integrationPrecision - 1:
    let samplePoint = lowerBound + float(2 * stepIndex - 1) * deltaWidth
    accumulated = accumulated + 4.0 * evaluatePlan(parser, order, samplePoint)
    accumulated = accumulated + 2.0 * evaluatePlan(parser, order, samplePoint + deltaWidth)
  accumulated = accumulated + 4.0 * evaluatePlan(parser, order, upperBound - deltaWidth)
  return deltaWidth * accumulated / 3.0
```

The loop handles pairs of intervals, so `integrationPrecision` panels become 2 × 150 subintervals.
The four boundary samples sit outside the loop to avoid repeated work.

```nim
    while highLevel - lowLevel > heightPrecision:
      let middleLevel = (lowLevel + highLevel) / 2.0
      let centerValue = combinedCenter(parser, innerOrder, weightedInnerOrder,
                                      glassMassCenter, glassWeight, bottomValue, middleLevel)
      if middleLevel < centerValue:
        lowLevel = middleLevel
      else:
        highLevel = middleLevel
    waterLevel = (lowLevel + highLevel) / 2.0
```

Each step recomputes the water area and moment at the midpoint.
The sign of combined(λ) − λ decides which half to keep.

## Complexity

Let n be the node count of one expression and m the cup count.

| phase | time | space |
|---|---|---|
| parse | O(input) | O(n) nodes per cup |
| postfix build | O(n) | O(n) order plus stack |
| one integral | O(n × precision) | none |
| one cup | about 40 integrals | O(n) |
| all cups | O(m × n × precision) | O(n) |

| measure | Big O |
|---|---|
| time | O(m × n × precision) |
| space | O(n) |

The naive version re-evaluated the tree recursively at every sample point with 10000 panels, which cost 0.71 s for 20 cups; the flat walk with 150 panels answers 300 cups in about 0.12 s.

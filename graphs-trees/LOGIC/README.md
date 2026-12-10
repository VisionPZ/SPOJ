# LOGIC — Logic (SPOJ)

<https://www.spoj.com/problems/LOGIC/>

## Problem

Build each described logic circuit on a 10 by 10 grid and run its test bit strings through it.

Input: `n`, then for each circuit a list of cells ending with `end`, then `t` test lines. Output: one result line per test, followed by a blank line per circuit.

The bounds from the statement:

| Item | Bound |
|---|---|
| Circuits | given by the first integer |
| Grid | 10 by 10 cells |
| Operations | `&`, `|`, `!`, `i`, `o` |
| Fan-in | 2 for `&` and `|`, 1 for `!`, `o`, `i` |
| Judge limit | 1 s, 1536 MB |

A cell description lists the cells that receive its output, ending with `..`.

The sample case:

```
1
00i 11 13 ..
02i 11 13 ..
11& 21 ..
21o ..
13| 23 ..
23o ..
end
4
00
01
10
11
```

```
00
01
01
11

```

## Idea

Order the cells once so every source comes before the cells it feeds, then evaluate that order for each test. Think of assembling a conveyor line: put each station in place before the stations that need its output.

Each description gives fan-out edges, which reverse into the inputs of a gate. A topological sort turns those edges into a straight evaluation order. Each test then costs one pass over the ordered cells.

Evaluating each output by a fresh search repeats shared work for every test. The single order reuses the circuit structure across all tests.

A topological order turns a graph of wires into a straight line of work.

## Why It Works

Four facts make the order valid.

1. Listing cell B in cell A's fan-out means A's output is one input of B.
2. The circuit has no recursive wires, so its edges form a directed acyclic graph.
3. A topological order places every cell after all of its sources, so each value is ready when used.
4. Input bits follow definition order, and output bits follow definition order, independent of coordinates.

The arrays that carry the circuit:

| Term | Meaning |
|---|---|
| `cellKinds[cellIndex]` | operation stored in a cell |
| `sourceBases[cellIndex]` | start of that cell's source entries |
| `targetBases[cellIndex]` | start of that cell's target entries |
| `inputPositions[cellIndex]` | definition rank of an input cell |
| `evaluationOrder` | cells in source-before-target order |

Flat arrays replace one object per wire and keep the pass contiguous.

A script trace of the sample circuit:

```
inputs [0, 2] outputs [21, 23]
cell 00 op i sources []
cell 02 op i sources []
cell 11 op & sources ['00', '02']
cell 13 op | sources ['00', '02']
cell 21 op o sources ['11']
cell 23 op o sources ['13']
00 -> 00  AND 0 OR 0
01 -> 01  AND 0 OR 1
10 -> 01  AND 0 OR 1
11 -> 11  AND 1 OR 1
```

The four generated results match the sample output line for line.

## Code

**Constants and readers.** Read lines and tokens by index, without allocating token objects.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const cellLimit = 100
const kindNone = 0
const kindAnd = 1
const kindOr = 2
const kindNot = 3
const kindInput = 4
const kindOutput = 5

proc nextLine(data: string, pos: var int): string =
  var text = ""
  while pos < data.len and data[pos] != '\n':
    text.add data[pos]
    pos += 1
  if pos < data.len: pos += 1
  return text

proc nextToken(text: string, pos: var int): string =
  while pos < text.len and text[pos] <= ' ': pos += 1
  var token = ""
  while pos < text.len and text[pos] > ' ':
    token.add text[pos]
    pos += 1
  return token

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

A line holds one cell or one test. `firstDigitValue` converts digit bytes.

**Buffered writer.** Hold result lines until a 256 KiB block fills.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One write serves many tests. `setLen 0` reuses the same allocation.

**Circuit parse.** Read one case, record each cell and each fan-out edge.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
discard nextLine(inputData, scanPos)

var cellKinds: array[cellLimit, int]
var inputPositions: array[cellLimit, int]
var sourceCounts: array[cellLimit, int]
var targetCounts: array[cellLimit, int]
var sourceBases: array[cellLimit, int]
var targetBases: array[cellLimit, int]
var cellValues: array[cellLimit, int]
var edgeFrom: seq[int]
var edgeTo: seq[int]
var sourceList: seq[int]
var targetList: seq[int]
var inputCells: seq[int]
var outputCells: seq[int]
var evaluationOrder: seq[int]
var readyCells: seq[int]

for caseIndex in 1 .. caseCount:
  for cellIndex in 0 ..< cellLimit:
    cellKinds[cellIndex] = kindNone
    inputPositions[cellIndex] = 0
    sourceCounts[cellIndex] = 0
    targetCounts[cellIndex] = 0
    cellValues[cellIndex] = 0
  edgeFrom.setLen 0
  edgeTo.setLen 0
  inputCells.setLen 0
  outputCells.setLen 0

  while true:
    let descriptionLine = nextLine(inputData, scanPos)
    var tokenPos = 0
    let headToken = nextToken(descriptionLine, tokenPos)
    if headToken == "end": break
    if headToken == "":
      if scanPos >= inputData.len: break
      continue
    if headToken.len < 3: continue
    let cellIndex = (int(headToken[0]) - firstDigitValue) * 10 +
                    int(headToken[1]) - firstDigitValue
    case headToken[2]
    of '&': cellKinds[cellIndex] = kindAnd
    of '|': cellKinds[cellIndex] = kindOr
    of '!': cellKinds[cellIndex] = kindNot
    of 'i':
      cellKinds[cellIndex] = kindInput
      inputPositions[cellIndex] = inputCells.len
      inputCells.add cellIndex
    of 'o':
      cellKinds[cellIndex] = kindOutput
      outputCells.add cellIndex
    else: cellKinds[cellIndex] = kindNone
    while true:
      let targetToken = nextToken(descriptionLine, tokenPos)
      if targetToken == ".." or targetToken == "": break
      if targetToken.len < 2: continue
      let targetIndex = (int(targetToken[0]) - firstDigitValue) * 10 +
                        int(targetToken[1]) - firstDigitValue
      edgeFrom.add cellIndex
      edgeTo.add targetIndex
```

The scan stops at `..`, so trailing text cannot shift the parser. `inputPositions` keeps definition order.

**Flat adjacency.** Count wires, then place them in contiguous slots.

```nim
  for edgeIndex in 0 ..< edgeFrom.len:
    sourceCounts[edgeTo[edgeIndex]] += 1
    targetCounts[edgeFrom[edgeIndex]] += 1

  var sourceRun = 0
  var targetRun = 0
  for cellIndex in 0 ..< cellLimit:
    sourceBases[cellIndex] = sourceRun
    targetBases[cellIndex] = targetRun
    sourceRun += sourceCounts[cellIndex]
    targetRun += targetCounts[cellIndex]
  sourceList.setLen edgeFrom.len
  targetList.setLen edgeFrom.len
  for edgeIndex in 0 ..< edgeFrom.len:
    let fromCell = edgeFrom[edgeIndex]
    let toCell = edgeTo[edgeIndex]
    sourceList[sourceBases[toCell]] = fromCell
    sourceBases[toCell] += 1
    targetList[targetBases[fromCell]] = toCell
    targetBases[fromCell] += 1

  for cellIndex in 0 ..< cellLimit:
    sourceBases[cellIndex] = sourceBases[cellIndex] - sourceCounts[cellIndex]
    targetBases[cellIndex] = targetBases[cellIndex] - targetCounts[cellIndex]
```

Each wire appears once as a source and once as a target. Prefix sums give each cell its slice.

**Topological order.** Ready cells feed the order, and each released target joins the queue.

```nim
  readyCells.setLen 0
  for cellIndex in 0 ..< cellLimit:
    if cellKinds[cellIndex] != kindNone and sourceCounts[cellIndex] == 0:
      readyCells.add cellIndex
  evaluationOrder.setLen 0
  var readyPos = 0
  while readyPos < readyCells.len:
    let cellIndex = readyCells[readyPos]
    readyPos += 1
    evaluationOrder.add cellIndex
    for edgeOffset in 0 ..< targetCounts[cellIndex]:
      let targetIndex = targetList[targetBases[cellIndex] + edgeOffset]
      sourceCounts[targetIndex] -= 1
      if sourceCounts[targetIndex] == 0:
        readyCells.add targetIndex
```

The loop visits at most 100 cells. The acyclic rule guarantees every defined cell enters the order.

**Test evaluation.** Apply one bit string and emit the outputs in definition order.

```nim
  let testCount = nextInt(inputData, scanPos)
  discard nextLine(inputData, scanPos)

  for testIndex in 0 ..< testCount:
    let testLine = nextLine(inputData, scanPos)
    var testBits: seq[int]
    var bitPos = 0
    while bitPos < testLine.len:
      let bitChar = testLine[bitPos]
      if bitChar == '0' or bitChar == '1':
        testBits.add int(bitChar) - firstDigitValue
      bitPos += 1
    for cellIndex in evaluationOrder:
      case cellKinds[cellIndex]
      of kindInput:
        if inputPositions[cellIndex] < testBits.len:
          cellValues[cellIndex] = testBits[inputPositions[cellIndex]]
        else:
          cellValues[cellIndex] = 0
      of kindAnd:
        let firstSource = sourceList[sourceBases[cellIndex]]
        let secondSource = sourceList[sourceBases[cellIndex] + 1]
        cellValues[cellIndex] = cellValues[firstSource] * cellValues[secondSource]
      of kindOr:
        let firstSource = sourceList[sourceBases[cellIndex]]
        let secondSource = sourceList[sourceBases[cellIndex] + 1]
        cellValues[cellIndex] = max(cellValues[firstSource], cellValues[secondSource])
      of kindNot:
        let onlySource = sourceList[sourceBases[cellIndex]]
        cellValues[cellIndex] = 1 - cellValues[onlySource]
      of kindOutput:
        let onlySource = sourceList[sourceBases[cellIndex]]
        cellValues[cellIndex] = cellValues[onlySource]
      else:
        cellValues[cellIndex] = 0
    var resultLine = ""
    for outputCell in outputCells:
      resultLine.add chr(cellValues[outputCell] + firstDigitValue)
    appendOutput(resultLine)
    outputBuffer.add '\n'
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

`inputPositions` fixes the earlier order bug and reads bits in definition order. The final blank line closes each circuit.

## Complexity

The graph is built once per circuit, then reused for all of its tests.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over every line | input bytes |
| Circuit build | one pass over cells and wires | two flat wire arrays |
| Topological order | one visit per cell and wire | one order array |
| One test | one visit per ordered cell | 100 stored values |
| Output | one write per 256 KiB block | output block |

At most 100 cells keep every per-test pass small.

| Measure | Big O |
|---|---|
| Time | O(C + W) per circuit, plus O(T * C) for evaluation |
| Space | O(C + W) for the circuit and one value array |

Here C is the cell count, W the wire count and T the test count. A fresh search from each output would repeat shared gate work for every test.

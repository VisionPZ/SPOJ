# STARGATE — Stargates (SPOJ)

<https://www.spoj.com/problems/STARGATE/>

## Problem

Planets join into connected groups through bidirectional stargates, and a query asks how many of a batch of pairs share a group. The stream mixes three jobs: start a fresh set of planets, create many links, or answer many pairs.

A line begins with `D`, `C`, or `Q` in either case. `D` starts a data set with planets 1 through its number. `C` and `Q` take two to five numbers: source, destination, count, destination step, and source step. Missing values use a count of one and a destination step of one when a count is present. A query prints the connected pair count, one space, and the disconnected pair count.

| item | bound |
|---|---|
| planets per data set | up to 6000000 |
| numbers per command | 1 to 5 |
| commands per file | large, one per line |
| judge limit | 100 ms, 1536 MB |

The planet count rules out rebuilding groups from scratch.

Sample input:

```
d 5
C 1 3
D 20
q 1 3
c 1 10 10
Q 1 2 18 1 1
```

Sample output:

```
0 1
9 9
```

## Idea

Stamp every planet in a group with the same badge, like writing one name on every page of a shared notebook. A disjoint-set union keeps each badge as a parent pointer. Following pointers reaches the group leader, and halving the pointers on the way keeps later lookups short.

The program also knows when no links exist yet. Every query then compares its two planets directly, so a query-only data set never pays root lookups. `D` fills the table with one native sweep, which marks every planet as its own one-member group.

One `int32` table answers every link and query.

## Why It Works

1. `D` records the planet limit, fills the table, and clears the link flag.
2. The fill writes `0xFF`, which is minus one in a 32-bit word.
3. A negative table value is a root, and its magnitude is the component size.
4. A non-negative table value is the parent index of that planet.
5. `findRoot` reads the parent, then the grandparent, and stores the grandparent one or two levels up.
6. `uniteNodes` attaches the smaller root under the larger root and adds the two sizes.
7. A query with no links counts a pair as connected only when both planets are the same value.
8. A query with links compares the two roots.
9. Each generated pair adds `sourceStep` and `destinationStep` times its index to the two starting planets.

| term | meaning |
|---|---|
| `parentNode` | one signed table holding parents and root sizes |
| `findRoot` | badge lookup with two-step path halving |
| `uniteNodes` | merge two groups by size |
| `planetLimit` | highest planet in the current data set |
| `tableReady` | true once a data set has filled the table |
| `hasLinks` | true after a link command since the last `D` |
| `outputBuffer` | fixed byte array for query answers |

Size checking and path halving keep every lookup nearly constant.

The sample trace shows where nine and nine come from:

```
D 20 starts the second data set
C 1 10 10 links planet 1 with planets 10 through 19
Q 1 2 18 1 1 tests (1,2),(2,3),...,(18,19)
pairs (10,11) through (18,19) are linked: 9 connected
pairs (1,2) through (9,10) are separate: 9 disconnected
```

The trace matches the sample output exactly.

Lowercase letters are shifted by `lowerCaseOffset` before dispatch. A query-only data set still compares values directly, and a data set with links uses the filled table.

## Code

The accepted implementation is `solution.cpp`; the quoted listing below is the earlier Nim version kept for reference.

**Input, constants, and fixed buffer sizes.** The stream is read once into a doubling buffer.

```nim
{.push checks: off.}
{.passC: "-O3".}

proc fastMemset(destination: pointer, fillByte: cint, byteCount: int): pointer {.importc: "memset", header: "<string.h>".}
proc fastMalloc(byteCount: int): pointer {.importc: "malloc", header: "<stdlib.h>".}

const firstDigitValue = 48
const lowerCaseOffset = 32
const initialReadBytes = 1 shl 16
const outputBlockBytes = 1 shl 18
const maxPlanets = 6000000

var inputData = ""
inputData.setLen(initialReadBytes)
var inputLength = 0

while true:
  if inputLength == inputData.len:
    inputData.setLen(inputData.len * 2)
  let bytesRead = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
  if bytesRead <= 0:
    break
  inputLength += bytesRead
```

The buffer doubles only when full, so the read is one linear pass.
`readBuffer` avoids a line call for every command.

**One signed table.** Negative values are root sizes and non-negative values are parents.

```nim
var parentNode: ptr UncheckedArray[int32] = nil

proc findRoot(planet: int): int =
  var current = planet
  while true:
    let parent = int(parentNode[current])
    if parent < 0:
      return current
    let grandparent = int(parentNode[parent])
    if grandparent < 0:
      return parent
    parentNode[current] = int32(grandparent)
    current = grandparent

proc uniteNodes(firstPlanet: int, secondPlanet: int) =
  var firstRoot = findRoot(firstPlanet)
  var secondRoot = findRoot(secondPlanet)
  if firstRoot == secondRoot:
    return
  if parentNode[firstRoot] > parentNode[secondRoot]:
    let swapRoot = firstRoot
    firstRoot = secondRoot
    secondRoot = swapRoot
  parentNode[firstRoot] = parentNode[firstRoot] + parentNode[secondRoot]
  parentNode[secondRoot] = int32(firstRoot)
```

Two steps per loop turn shorten the chain faster than one step.
A negative size at the root avoids a second size table.

**Fixed output array.** `appendInt` writes digits from the back into the same bytes.

```nim
var outputBuffer: array[outputBlockBytes, char]
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendInt(value: int64) =
  if outputLength + 24 > outputBuffer.len:
    flushOutput()
  if value == 0:
    outputBuffer[outputLength] = '0'
    outputLength += 1
    return
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digitCount += 1
    remaining = remaining div 10
  outputLength += digitCount
  var writePos = outputLength
  remaining = value
  while remaining > 0:
    writePos -= 1
    outputBuffer[writePos] = chr(firstDigitValue + int(remaining mod 10))
    remaining = remaining div 10
```

Digits are written into the block, never into a temporary string.
The block flushes only when it fills.

**Command loop.** Each line is parsed straight from `inputData` into five local integers.

```nim
let dataPtr = cast[ptr UncheckedArray[char]](addr inputData[0])
var scanPos = 0
var planetLimit = -1
var tableReady = false
var hasLinks = false

while scanPos < inputLength:
  var lineEnd = scanPos
  while lineEnd < inputLength and dataPtr[lineEnd] != '\n':
    lineEnd += 1
  var cursor = scanPos
  while cursor < lineEnd and dataPtr[cursor] <= ' ':
    cursor += 1
  if cursor < lineEnd:
    var command = dataPtr[cursor]
    cursor += 1
    if command >= 'a' and command <= 'z':
      command = chr(int(command) - lowerCaseOffset)
    var numbersRead = 0
    var firstNumber = 0
    var secondNumber = 0
    var thirdNumber = 0
    var fourthNumber = 0
    var fifthNumber = 0
    while cursor < lineEnd and numbersRead < 5:
      while cursor < lineEnd and dataPtr[cursor] <= ' ':
        cursor += 1
      if cursor >= lineEnd:
        break
      var sign = 1
      if dataPtr[cursor] == '-':
        sign = -1
        cursor += 1
      var value = 0
      while cursor < lineEnd and dataPtr[cursor] >= '0' and dataPtr[cursor] <= '9':
        value = value * 10 + int(dataPtr[cursor]) - firstDigitValue
        cursor += 1
      value = value * sign
      case numbersRead
      of 0: firstNumber = value
      of 1: secondNumber = value
      of 2: thirdNumber = value
      of 3: fourthNumber = value
      else: fifthNumber = value
      numbersRead += 1
    if command == 'D' and numbersRead >= 1:
      planetLimit = firstNumber
      if parentNode == nil:
        parentNode = cast[ptr UncheckedArray[int32]](fastMalloc((maxPlanets + 1) * sizeof(int32)))
      discard fastMemset(parentNode, 0xFF, (planetLimit + 1) * sizeof(int32))
      tableReady = true
      hasLinks = false
    elif (command == 'C' or command == 'Q') and numbersRead >= 2:
      let sourcePlanet = firstNumber
      let destinationPlanet = secondNumber
      var pairCount = 1
      var destinationStep = 0
      var sourceStep = 0
      if numbersRead >= 3:
        pairCount = thirdNumber
        destinationStep = 1
      if numbersRead >= 4:
        destinationStep = fourthNumber
      if numbersRead >= 5:
        sourceStep = fifthNumber
      if command == 'C':
        if not tableReady:
          if parentNode == nil:
            parentNode = cast[ptr UncheckedArray[int32]](fastMalloc((maxPlanets + 1) * sizeof(int32)))
          if planetLimit < 0:
            planetLimit = maxPlanets
          discard fastMemset(parentNode, 0xFF, (planetLimit + 1) * sizeof(int32))
          tableReady = true
        hasLinks = true
        for pairIndex in 0 .. pairCount - 1:
          let firstPlanet = sourcePlanet + pairIndex * sourceStep
          let secondPlanet = destinationPlanet + pairIndex * destinationStep
          if firstPlanet >= 1 and firstPlanet <= planetLimit and secondPlanet >= 1 and secondPlanet <= planetLimit:
            uniteNodes(firstPlanet, secondPlanet)
      else:
        var connectedPairs: int64 = 0
        var disconnectedPairs: int64 = 0
        if not hasLinks:
          for pairIndex in 0 .. pairCount - 1:
            let firstPlanet = sourcePlanet + pairIndex * sourceStep
            let secondPlanet = destinationPlanet + pairIndex * destinationStep
            if firstPlanet == secondPlanet:
              connectedPairs += 1
            else:
              disconnectedPairs += 1
        else:
          for pairIndex in 0 .. pairCount - 1:
            let firstPlanet = sourcePlanet + pairIndex * sourceStep
            let secondPlanet = destinationPlanet + pairIndex * destinationStep
            if firstPlanet >= 1 and firstPlanet <= planetLimit and secondPlanet >= 1 and secondPlanet <= planetLimit:
              if findRoot(firstPlanet) == findRoot(secondPlanet):
                connectedPairs += 1
              else:
                disconnectedPairs += 1
        appendInt(connectedPairs)
        outputBuffer[outputLength] = ' '
        outputLength += 1
        appendInt(disconnectedPairs)
        outputBuffer[outputLength] = '\n'
        outputLength += 1
  scanPos = lineEnd + 1

flushOutput()
```

The parser stops each line at its newline, so commands never bleed together.
`D` allocates the table once and fills it for the new data set.
A query without links skips root lookups and compares the two values.
Only query lines produce output, one answer line each.

## Complexity

Each pair costs a constant parse step plus one or two near-constant root lookups.

| phase | time | space |
|---|---|---|
| input read | one pass over the bytes | one doubling buffer |
| `D` command | one fill of the table | four bytes per planet |
| `C` command | one union per pair | none |
| `Q` command | two lookups or one compare per pair | none |
| output | one byte per digit | one fixed block |

The table uses one signed 32-bit word per planet.

| measure | Big O |
|---|---|
| time | O(N + P alpha(N) + B) with P pairs and B output bytes |
| space | O(N + input bytes) |

A fresh graph search per query would cost O(N P) or worse.

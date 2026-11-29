# HIKE — Hike on a Graph (SPOJ)

<https://www.spoj.com/problems/HIKE/>

## Problem

Three pieces start on vertices of a complete colored graph. Move one piece along an arrow whose color matches the arrow between the other two pieces, and find the fewest moves that bring all pieces to one vertex.

Each case gives `n` and three start vertices, then an `n` by `n` matrix of colors. A case with `n = 0` ends the input. Output the minimum move count, or the word "impossible".

| Item | Bound |
|---|---|
| Vertices `n` per case | 1 to 50 |
| Start vertices | 1 to `n` |
| States | at most 125000 |
| Judge limit | 1 s, 1536 MB |

The state count, not the number of colors, sets the memory bound.

The sample input:

```
3 1 2 3
r b r
b b b
r b r
2 1 2 2
y g
g y
0
```

The sample output:

```
2
impossible
```

## Idea

Treat the three current positions as one state, then explore states in move order. The first state with all pieces together gives the answer.

Think of a maze whose rooms are triples of locations, with one move leading to the next room.

The algorithm runs breadth-first search over at most `n` cubed states. Each state tries three pieces and `n` targets, so one case costs `O(n^4)` work.

Trying move sequences without remembering visited triples revisits the same states again and again.

A visited triple removes that repeated work and makes the shortest answer direct.

## Why It Works

1. The next legal move depends only on the three current positions, so one triple holds all information needed later.
2. Breadth-first search settles states by increasing distance from the start, so the first matching triple has the minimum move count.
3. A move to the current position leaves the triple unchanged, and the visited check discards it safely.
4. Every triple is stored once in `distance`, so the search cannot loop forever.

The values used by the search:

| Term | Meaning |
|---|---|
| `stateCount` | number of triples, equal to `n` cubed |
| `initialState` | encoded start triple |
| `firstColor`, `secondColor`, `thirdColor` | colors between the two opponents for each move |
| `nextDistance` | distance assigned to newly reached triples |
| `distance` | recorded move count, or -1 for unseen triples |

The table maps each line of the search to one array operation.

A script-generated trace of the first sample case:

```
start (1,2,3), opponents 2 and 3 have color b
piece 1 moves along b to 2 -> (2,2,3), 1 move
opponents 2 and 2 have loop color b
piece 3 moves along b to 2 -> (2,2,2), 2 moves
```

Two moves gather the pieces, matching the sample answer.

## Code

`firstDigitValue` decodes digits and `flushBlockBytes` bounds each output write.

```nim
import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
```

The integer reader and letter reader share the same input buffer.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextLetter(data: string, pos: var int): char =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let letter = data[pos]
  pos += 1
  return letter
```

**Breadth-first search.** Decode one triple, then try moving each piece along matching arrows.

```nim
proc shortestGame(vertexCount, startFirst, startSecond, startThird: int, colors: seq[char]): int =
  let stateCount = vertexCount * vertexCount * vertexCount
  var distance = repeat(-1, stateCount)
  var queue = newSeq[int](stateCount)
  var queueHead = 0
  var queueTail = 0
  let initialState = startFirst * vertexCount * vertexCount + startSecond * vertexCount + startThird
  distance[initialState] = 0
  queue[queueTail] = initialState
  queueTail += 1
  while queueHead < queueTail:
    let state = queue[queueHead]
    queueHead += 1
    let thirdPiece = state mod vertexCount
    let secondPiece = (state div vertexCount) mod vertexCount
    let firstPiece = state div (vertexCount * vertexCount)
    if firstPiece == secondPiece and secondPiece == thirdPiece:
      return distance[state]
    let nextDistance = distance[state] + 1
    let firstColor = colors[secondPiece * vertexCount + thirdPiece]
    for target in 0..<vertexCount:
      if colors[firstPiece * vertexCount + target] == firstColor:
        let nextState = target * vertexCount * vertexCount + secondPiece * vertexCount + thirdPiece
        if distance[nextState] == -1:
          distance[nextState] = nextDistance
          queue[queueTail] = nextState
          queueTail += 1
    let secondColor = colors[firstPiece * vertexCount + thirdPiece]
    for target in 0..<vertexCount:
      if colors[secondPiece * vertexCount + target] == secondColor:
        let nextState = firstPiece * vertexCount * vertexCount + target * vertexCount + thirdPiece
        if distance[nextState] == -1:
          distance[nextState] = nextDistance
          queue[queueTail] = nextState
          queueTail += 1
    let thirdColor = colors[firstPiece * vertexCount + secondPiece]
    for target in 0..<vertexCount:
      if colors[thirdPiece * vertexCount + target] == thirdColor:
        let nextState = firstPiece * vertexCount * vertexCount + secondPiece * vertexCount + target
        if distance[nextState] == -1:
          distance[nextState] = nextDistance
          queue[queueTail] = nextState
          queueTail += 1
  return -1
```

The loop bound `stateCount` covers every triple. Three color loops cover the three pieces, and the visited test avoids repeats. A full search costs `O(n^4)` steps.

**Driver.** Read until the zero sentinel, then write one result per case.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""

while true:
  let vertexCount = nextInt(inputData, scanPos)
  if vertexCount == 0: break
  let startFirst = nextInt(inputData, scanPos) - 1
  let startSecond = nextInt(inputData, scanPos) - 1
  let startThird = nextInt(inputData, scanPos) - 1
  var colors = newSeq[char](vertexCount * vertexCount)
  for colorIndex in 0..<vertexCount * vertexCount:
    colors[colorIndex] = nextLetter(inputData, scanPos)
  let answer = shortestGame(vertexCount, startFirst, startSecond, startThird, colors)
  if answer < 0:
    outputBuffer.add "impossible\n"
  else:
    outputBuffer.add $answer
    outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
```

Start positions become zero-based, like the color matrix. A negative answer prints "impossible", and the final write covers the tail.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Search | at most `n` cubed states times `3n` moves | two arrays of `n` cubed |
| Output | one write per block | block buffer |

The search dominates; reading and writing stay linear.

| Measure | Big O |
|---|---|
| Time | `O(n^4)` per case |
| Space | `O(n^3)` per case |

Exploring move sequences without a visited set grows exponentially, while the triple graph stays bounded by 125000 states.

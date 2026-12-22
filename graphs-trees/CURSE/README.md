# CURSE — The Pharaoh Curse (SPOJ)

https://www.spoj.com/problems/CURSE/

## Problem

An explorer is trapped in a walled grid. Up to two stone blocks can be pushed one cell at a time. Every button in the floor must be held down at once, and only blocks can hold them. Find the fewest one-cell moves until all buttons are held and the explorer stands on the exit, or report that escape is impossible.

Input contract: the first line holds the number of cases. Each case starts with `h` and `w`. Then come `h` lines of `w` characters. In them, `#` is a wall and `.` is empty floor. The letters are `S` for the explorer, `X` for a block, `B` for a button and `E` for the exit. The exit sits on the border, and the border holds nothing else except walls.

Output contract: one line per case with the minimum step count, or `impossible`.

| Item | Limit |
|---|---|
| Grid height and width | at most 50 |
| Empty floor cells | at most 100 |
| Blocks | at most 2 |
| Exits | exactly 1, on the border |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Sample:

```
3
7 8
########
#..S...#
#.####.#
#.#.XB.#
#.####.#
#......E
########
7 8
########
#..S...#
#.####.#
#.#.BX.#
#.####.#
#......E
########
4 8
##E#####
#...####
#SX.XBB#
########
```

Sample output:

```
impossible
10
19
```

## Idea

The maze is not the search space. The search space is every arrangement of the explorer and the blocks. One move rewrites that arrangement by one step, so the shortest escape is a shortest path in a graph whose nodes are arrangements. Think of tracking every possible seating arrangement at a table, one swap at a time.

The algorithm is a breadth-first search over states. A state is the explorer cell plus the two block cells, sorted. Each state costs four neighbor checks to expand. The naive alternative tries walk routes and push orders separately, and the combinations explode; the search shares their common prefixes instead.

## Why It Works

1. Every legal move, walk or push, costs exactly one step, so breadth-first layers match step counts.
2. The first goal state leaving the queue has the minimum count, because all earlier states are closer.
3. Blocks are identical, so sorting the two block positions merges mirror arrangements into one state.
4. A block on a button stays there until pushed away. The goal test reads the block cells, so it decides button coverage exactly.
5. A sentinel cell fills the unused block slot, so cases with 0, 1 or 2 blocks share one loop.
6. The flat index multiplies the explorer cell by `slotBase` twice and adds the two block cells, which gives an O(1) visited check.

| Term | Meaning |
|---|---|
| state | explorer cell, low block cell, high block cell |
| `slotBase` | number of walkable cells + 1 |
| walk | the explorer moves to a free neighbor |
| push | the explorer moves into a block and the block moves one cell further |
| goal | explorer on the exit and every button equals a block cell |
| bound | `slotBase` cubed states, at most 107 cubed |

Worked example on this 5 by 5 maze:

```
#####
#S..#
#.X.#
#.B.#
#E###
```

Walk from the explorer to the cell above the block: 1 step. Push the block down onto the button: 1 step. The explorer now stands where the block was. Walk left, down, down to the exit: 3 steps. The total is 5.

## Code

Bulk input: one read of the whole stream, then a hand scanner over the buffer. The scanner treats any byte at or below 32 as a separator, so spaces, tabs, carriage returns and newlines all parse the same way.

```nim
var inputData = ""
var inputLine = ""
while stdin.readLine(inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc skipSpace(text: string) =
  while scanPos < text.len and int(text[scanPos]) <= 32:
    inc scanPos

proc nextInt(text: string): int =
  skipSpace(text)
  var value = 0
  while scanPos < text.len and text[scanPos] >= '0' and text[scanPos] <= '9':
    value = value * 10 + (int(text[scanPos]) - 48)
    inc scanPos
  value

proc nextToken(text: string): string =
  skipSpace(text)
  let start = scanPos
  while scanPos < text.len and int(text[scanPos]) > 32:
    inc scanPos
  result = text[start ..< scanPos]
```

Grid mapping: every walkable cell gets a small index, and the special characters record their role. Walls keep -1.

```nim
  var cellId = newSeq[int](height * width)
  for index in 0 ..< height * width:
    cellId[index] = -1
  var cellCount = 0
  var playerCell = -1
  var exitCell = -1
  var boxCells: seq[int] = @[]
  var buttonCells: seq[int] = @[]
  for row in 0 ..< height:
    for column in 0 ..< width:
      let ch = gridRows[row][column]
      if ch != wallCharacter:
        cellId[row * width + column] = cellCount
        if ch == 'S':
          playerCell = cellCount
        elif ch == 'E':
          exitCell = cellCount
        elif ch == 'X':
          boxCells.add cellCount
        elif ch == 'B':
          buttonCells.add cellCount
        inc cellCount
```

Early rejection: more buttons than blocks can never be held.

```nim
  let boxCount = boxCells.len
  if buttonCells.len > boxCount:
    outputBuffer.add "impossible\n"
    continue
```

Neighbor table: four directions per cell, -1 marks a wall or the outside.

```nim
  var neighborCell = newSeq[array[directionCount, int]](cellCount)
  for row in 0 ..< height:
    for column in 0 ..< width:
      let id = cellId[row * width + column]
      if id < 0:
        continue
      for direction in 0 ..< directionCount:
        let nextRow = row + directionRow[direction]
        let nextColumn = column + directionColumn[direction]
        if nextRow >= 0 and nextRow < height and nextColumn >= 0 and nextColumn < width:
          neighborCell[id][direction] = cellId[nextRow * width + nextColumn]
        else:
          neighborCell[id][direction] = -1
```

State space and stamping: a stamp marks the current case, so the visited arrays never need clearing between cases.

```nim
  let sentinel = cellCount
  let slotBase = cellCount + 1
  var firstBox = sentinel
  var secondBox = sentinel
  if boxCount > 0:
    firstBox = boxCells[0]
  if boxCount > 1:
    secondBox = boxCells[1]

  let stateSpace = slotBase * slotBase * slotBase
  if visitedStamp.len < stateSpace:
    visitedStamp = newSeq[int32](stateSpace)
    stateDistance = newSeq[int32](stateSpace)
  inc currentStamp

  var queue: seq[int32] = @[]
  let startState = (playerCell * slotBase + firstBox) * slotBase + secondBox
  visitedStamp[startState] = currentStamp
  stateDistance[startState] = 0
  queue.add int32(startState)
```

Goal test: the exit must hold the explorer and every button must equal one of the block cells.

```nim
  while head < queue.len:
    let state = int(queue[head])
    inc head
    let distance = int(stateDistance[state])
    let boxHigh = state mod slotBase
    let remainder = state div slotBase
    let boxLow = remainder mod slotBase
    let player = remainder div slotBase
    var allPressed = player == exitCell
    if allPressed:
      for button in buttonCells:
        if button != boxLow and button != boxHigh:
          allPressed = false
    if allPressed:
      answer = distance
      break
```

Transition: a free neighbor is a walk; a neighbor holding a block is a push when the cell beyond is free. Re-sorting keeps the block pair canonical.

```nim
    for direction in 0 ..< directionCount:
      let next = neighborCell[player][direction]
      if next < 0:
        continue
      if next == boxLow or next == boxHigh:
        let beyond = neighborCell[next][direction]
        if beyond < 0 or beyond == boxLow or beyond == boxHigh:
          continue
        var newLow = boxLow
        var newHigh = boxHigh
        if next == boxLow:
          newLow = beyond
        else:
          newHigh = beyond
        if newLow > newHigh:
          let swap = newLow
          newLow = newHigh
          newHigh = swap
        let newState = (next * slotBase + newLow) * slotBase + newHigh
        if visitedStamp[newState] != currentStamp:
          visitedStamp[newState] = currentStamp
          stateDistance[newState] = int32(distance + 1)
          queue.add int32(newState)
      else:
        let newState = (next * slotBase + boxLow) * slotBase + boxHigh
        if visitedStamp[newState] != currentStamp:
          visitedStamp[newState] = currentStamp
          stateDistance[newState] = int32(distance + 1)
          queue.add int32(newState)
```

Output: answers collect in one buffer and leave in a single write.

```nim
  if answer >= 0:
    outputBuffer.add $answer
    outputBuffer.add '\n'
  else:
    outputBuffer.add "impossible\n"

stdout.write outputBuffer
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Parse one case | O(h * w) | O(h * w) |
| Build the neighbor table | O(h * w) | O(cells * 4) |
| Breadth-first search | O(cells cubed) | O(cells cubed) |
| Total per case | O(h * w + cells cubed) | O(cells cubed) |

Here cells counts walkable cells. With at most two blocks and at most two usable buttons, cells stays near 106, so the state bound is about 1.2 million.

Big O: O(h * w + n^3) time and O(n^3) space for n walkable cells.

The naive form enumerates walk routes and push orders as separate trees, which grows exponentially with the number of moves. The state search collapses all routes that reach the same arrangement.

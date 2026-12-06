# MMAHWIRE — Manhattan Wire (SPOJ)

<https://www.spoj.com/problems/MMAHWIRE/>

## Problem

Draw two wires through a grid, one joining the two cells marked 2 and one joining the two cells marked 3. A wire steps between side-adjacent cells that are not blocked, and the two wires may not share a cell. Report the smallest total number of cell borders crossed, or 0 when no pair of wires exists.

Each dataset starts with the row count `n` and column count `m`. The next `n` rows hold `m` digits: 0 is empty, 1 is an obstacle, and 2 and 3 mark the wire ends. A line `0 0` ends the input. Print one total per dataset.

| item | bound |
|---|---|
| rows `n` | 2 to 9 |
| columns `m` | 2 to 9 |
| datasets | until the `0 0` line |
| judge limit | 100 ms, 1536 MB |

The tiny board drives the design: a frontier state fits in one machine word.

Sample input:

```
5 5
0 0 0 0 0
0 0 0 3 0
2 0 2 0 0
1 0 1 1 1
0 0 0 0 3
2 3
2 2 0
0 3 3
6 5
2 0 0 0 0
0 3 0 0 0
0 0 0 0 0
1 1 1 0 0
0 0 0 0 0
0 0 2 3 0
0 0
```

Sample output:

```
18
2
17
```

## Idea

Sweep the board like a comb pulled across a row: only the loose wire ends at the comb's teeth matter, not the cells behind them. This is a frontier dynamic program, also called a plug DP. Each cell is visited once, and the state records how the partial wires cross the cut between processed and unprocessed cells.

Each frontier slot holds one of four things: empty, one end of an unfinished uncolored segment, the matching other end, or a segment end already tied to one of the two terminals. An uncolored segment has exactly two ends, so one slot stores the distance to its partner and the partner stores the negative direction. A terminal end carries its wire color. At each cell the program tries every legal local pattern: unused, pass straight, turn, join two ends, start a new segment, or stop at a terminal. Every new edge adds one to the cost.

Making the partner distance explicit is the speed trick. The older version stored pair labels and renumbered them after every move. Now a move rewrites two slots, so the inner loop avoids a ten-slot canonicalization pass. The number of frontier states stays bounded by the non-crossing pairings of ten slots, a few thousand shapes on a nine-wide board.

Enumerating one wire path instead is exponential, because a wide-open board has astronomically many simple paths.

Takeaway: name each end's partner directly, and every cell transition becomes a constant-time edit.

## Why It Works

1. The processed cells form a prefix in row-major order, so every wire edge between processed and unprocessed cells crosses the frontier exactly once.
2. A segment with no terminal has two frontier ends; a segment with one terminal has one; a segment with both terminals is complete and leaves the frontier.
3. Two wires in the plane cannot cross, so the frontier pairing is non-crossing.
4. A code from 1 to 9 at slot i points to its partner at slot i+code; a code from 17 to 25 points to slot i-(code-16). The partner is stored, not inferred.
5. The local transition list covers every legal cell degree: 0 or 2 for an empty cell and 1 for a terminal.
6. Joining the two ends of the same pair would close a loop with no terminal, so that move is skipped.
7. A greedy feasible pair gives an upper bound, so a state whose cost already exceeds that bound cannot lead to a better total.
8. The final all-empty state means both wires are complete, and its cost is the total border count.

| term | meaning |
|---|---|
| `state` | packed frontier slots, five bits each |
| `left` | plug entering the current cell from the left |
| `up` | plug entering the current cell from above |
| `openLimit` | largest slot distance, nine on a nine-wide board |
| `closeBase` | first code of a closing end |
| `unmatchedTwo`, `unmatchedThree` | ends already attached to a terminal |
| `upperBound` | cost of a greedy feasible pair, used only for pruning |

The table names the values that move through the frontier.

A script trace of the second sample dataset, a 2 by 3 board with the rows 2 2 0 and 0 3 3, shows the state count at each cell:

```
cell r0c0 kind=2: 2 states, min cost 1
cell r0c1 kind=2: 3 states, min cost 1
cell r0c2 kind=0: 2 states, min cost 1
cell r1c0 kind=0: 1 states, min cost 1
cell r1c1 kind=3: 1 states, min cost 2
cell r1c2 kind=3: 1 states, min cost 2
answer 2
```

The first wire takes the horizontal border between the two 2 cells, the second takes the border between the two 3 cells, and the final state costs 2, matching the sample.

## Code

**Frontier word and state table.** A packed word holds the slots, and an open-addressing map keeps the cheapest cost per state.

```nim
const slotBits = 5
const slotMask = 31'u64
const openLimit = 9
const closeBase = 16
const unmatchedTwo = 11
const unmatchedThree = 12
const unreachableCost = 1000000000
const hashTableBits = 15
const hashTableSize = 1 shl hashTableBits
const statePayloadMask = (1'u64 shl 50) - 1'u64
const stateCostShift = 50

type StateTable = object
  keys: seq[uint64]
  slots: seq[int]

proc mixState(value: uint64): uint64 {.inline.} =
  return (value + 0x9e3779b97f4a7c15'u64) * 0xbf58476d1ce4e5b9'u64

proc initStateTable(): StateTable =
  result.keys = newSeq[uint64](hashTableSize)
  result.slots = newSeq[int](0)

proc clearTable(table: var StateTable) =
  for slot in table.slots:
    table.keys[slot] = 0'u64
  table.slots.setLen(0)

proc relax(table: var StateTable, state: uint64, cost: int) {.inline.} =
  let key = state + 1'u64
  var slot = int(mixState(state) shr uint64(64 - hashTableBits))
  while true:
    let entry = table.keys[slot]
    if entry == 0'u64:
      table.keys[slot] = key or (uint64(cost) shl stateCostShift)
      table.slots.add slot
      break
    if (entry and statePayloadMask) == key:
      if cost < int(entry shr stateCostShift):
        table.keys[slot] = key or (uint64(cost) shl stateCostShift)
      break
    slot = (slot + 1) and (hashTableSize - 1)
```

Five bits hold one slot, so ten slots fit in fifty bits. A state is stored as `state + 1`, which leaves zero as the empty marker. The cost rides in the top bits of the same word, so one array holds the key and the value together. `clearTable` walks the used slots and zeroes them, which keeps the table small enough to stay in cache.

**Slot helpers.** Read, write, classify, find the partner, and link two ends.

```nim
proc getSlot(state: uint64, index: int): int {.inline.} =
  return int((state shr uint64(index * slotBits)) and slotMask)

proc setSlot(state: uint64, index: int, code: int): uint64 {.inline.} =
  let shift = uint64(index * slotBits)
  return (state and not (slotMask shl shift)) or (uint64(code) shl shift)

proc isPairCode(code: int): bool {.inline.} =
  return (code >= 1 and code <= openLimit) or
         (code >= closeBase + 1 and code <= closeBase + openLimit)

proc pairPartner(position, code: int): int {.inline.} =
  if code >= 1 and code <= openLimit:
    return position + code
  return position - (code - closeBase)

proc linkPair(state: uint64, first, second: int): uint64 {.inline.} =
  var low = first
  var high = second
  if low > high:
    low = second
    high = first
  var result = setSlot(state, low, high - low)
  result = setSlot(result, high, closeBase + (high - low))
  return result
```

An opening end stores the distance to its partner; a closing end stores the same distance with the `closeBase` offset. `pairPartner` returns the other slot in constant time. `linkPair` writes both ends of a new pair.

**Greedy bound.** A breadth-first search for each wire, in both orders, gives a feasible total.

```nim
proc greedyBound(height, width: int, kinds, twoCells, threeCells: seq[int]): int =
  var best = unreachableCost
  for order in 0 .. 1:
    var blocked = newSeq[bool](height * width)
    for index in 0 .. blocked.high:
      blocked[index] = kinds[index] == 1
    var firstStart = twoCells[0]
    var firstTarget = twoCells[1]
    var secondStart = threeCells[0]
    var secondTarget = threeCells[1]
    var firstForbidden = threeCells
    var secondForbidden = twoCells
    if order == 1:
      firstStart = threeCells[0]
      firstTarget = threeCells[1]
      secondStart = twoCells[0]
      secondTarget = twoCells[1]
      firstForbidden = twoCells
      secondForbidden = threeCells
    for forbidden in firstForbidden:
      blocked[forbidden] = true
    var pathCells = newSeq[int](0)
    let firstLength = shortestPath(height, width, kinds, blocked, firstStart, firstTarget, pathCells)
    if firstLength < 0:
      continue
    let firstPath = pathCells
    for index in 0 .. blocked.high:
      blocked[index] = kinds[index] == 1
    for cell in firstPath:
      blocked[cell] = true
    for forbidden in secondForbidden:
      blocked[forbidden] = true
    let secondLength = shortestPath(height, width, kinds, blocked, secondStart, secondTarget, pathCells)
    if secondLength < 0:
      continue
    let total = firstLength + secondLength
    if total < best:
      best = total
  return best
```

The first search blocks the other wire's terminals. After it finishes, its cells join the blocked set for the second search. The smaller of the two orders is a valid upper bound for pruning.

**Early rejection and cell transitions.** Two cheap tests remove hopeless boards before the sweep, and one pass over the cells runs the transitions.

```nim
proc boundaryAlternates(height, width: int, kinds: seq[int]): bool =
  var order: array[4, int]
  var count = 0
  for column in 0 .. width - 1:
    let cellKind = kinds[column]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  for row in 1 .. height - 1:
    let cellKind = kinds[row * width + width - 1]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  for column in countdown(width - 2, 0):
    let cellKind = kinds[(height - 1) * width + column]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  for row in countdown(height - 2, 1):
    let cellKind = kinds[row * width]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  if count != 4:
    return false
  return order[0] == order[2] and order[1] == order[3] and order[0] != order[1]

proc colorReaches(height, width: int, kinds: seq[int], startCell, targetCell: int,
                  forbidden: seq[int]): bool =
  var seen = newSeq[bool](height * width)
  var queue = newSeq[int](height * width)
  var head = 0
  var tail = 0
  queue[0] = startCell
  tail = 1
  seen[startCell] = true
  for cell in forbidden:
    seen[cell] = true
  seen[startCell] = false
  while head < tail:
    let cell = queue[head]
    head += 1
    if cell == targetCell:
      return true
    let row = cell div width
    let column = cell mod width
    if row > 0:
      let nextCell = cell - width
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
    if row + 1 < height:
      let nextCell = cell + width
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
    if column > 0:
      let nextCell = cell - 1
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
    if column + 1 < width:
      let nextCell = cell + 1
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
  return false

proc solveGrid(height, width: int, kinds, twoCells, threeCells: seq[int]): int =
  if boundaryAlternates(height, width, kinds):
    return 0
  if not colorReaches(height, width, kinds, twoCells[0], twoCells[1], threeCells):
    return 0
  if not colorReaches(height, width, kinds, threeCells[0], threeCells[1], twoCells):
    return 0
  let upperBound = greedyBound(height, width, kinds, twoCells, threeCells)
  stateTableA.clearTable()
  stateTableB.clearTable()
  relax(stateTableA, 0'u64, 0)
  for row in 0 .. height - 1:
    for column in 0 .. width - 1:
      let cellKind = kinds[row * width + column]
      let rightOk = column + 1 < width
      let downOk = row + 1 < height
      stateTableB.clearTable()
      for rawSlot in stateTableA.slots:
        let entry = stateTableA.keys[rawSlot]
        let state = (entry and statePayloadMask) - 1'u64
        let cost = int(entry shr stateCostShift)
        let left = getSlot(state, width)
        let up = getSlot(state, column)
        if cellKind == 1:
          if left == 0 and up == 0:
            relax(stateTableB, state, cost)
        elif cellKind == 2 or cellKind == 3:
          let color = if cellKind == 2: unmatchedTwo else: unmatchedThree
          if left != 0 and up != 0:
            continue
          if left != 0 or up != 0:
            let code = if left != 0: left else: up
            let position = if left != 0: width else: column
            let cleared = setSlot(state, position, 0)
            if isPairCode(code):
              let other = pairPartner(position, code)
              relax(stateTableB, setSlot(cleared, other, color), cost)
            elif code == color:
              relax(stateTableB, cleared, cost)
          else:
            if rightOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(state, width, color), cost + 1)
            if downOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(state, column, color), cost + 1)
        elif left == 0 and up == 0:
          relax(stateTableB, state, cost)
          if rightOk and downOk and cost + 2 <= upperBound:
            relax(stateTableB, linkPair(state, width, column), cost + 2)
        elif left != 0 and up != 0:
          let cleared = setSlot(setSlot(state, width, 0), column, 0)
          let leftIsPair = isPairCode(left)
          let upIsPair = isPairCode(up)
          if leftIsPair and upIsPair:
            let leftPartner = pairPartner(width, left)
            let upPartner = pairPartner(column, up)
            if leftPartner == column:
              continue
            relax(stateTableB, linkPair(cleared, leftPartner, upPartner), cost)
          elif leftIsPair:
            if up != unmatchedTwo and up != unmatchedThree:
              continue
            relax(stateTableB, setSlot(cleared, pairPartner(width, left), up), cost)
          elif upIsPair:
            if left != unmatchedTwo and left != unmatchedThree:
              continue
            relax(stateTableB, setSlot(cleared, pairPartner(column, up), left), cost)
          elif left == up:
            relax(stateTableB, cleared, cost)
        else:
          let code = if left != 0: left else: up
          let position = if left != 0: width else: column
          let cleared = setSlot(state, position, 0)
          if isPairCode(code):
            let other = pairPartner(position, code)
            if rightOk and cost + 1 <= upperBound:
              relax(stateTableB, linkPair(cleared, other, width), cost + 1)
            if downOk and cost + 1 <= upperBound:
              relax(stateTableB, linkPair(cleared, other, column), cost + 1)
          else:
            if rightOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(cleared, width, code), cost + 1)
            if downOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(cleared, column, code), cost + 1)
      swap(stateTableA, stateTableB)
      if stateTableA.slots.len == 0:
        return 0
  for rawSlot in stateTableA.slots:
    let entry = stateTableA.keys[rawSlot]
    if (entry and statePayloadMask) == 1'u64:
      return int(entry shr stateCostShift)
  return 0
```

`boundaryAlternates` lists the terminals around the outer border. When the two colors alternate, the wires must cross, so the answer is 0. `colorReaches` checks that each color still has a path when the other color's terminals are blocked; a failed check also answers 0. Obstacles require empty incoming plugs. A terminal keeps one incident edge and carries its color. An empty cell with two incoming plugs joins their segments, and an empty cell with none may start a new pair. The final check looks for the state word zero, stored as key one.

**Driver.** The reader loads one dataset, locates the four terminals, and writes one total.

```nim
while scanPos < inputData.len:
  let gridHeight = nextInt(inputData, scanPos)
  let gridWidth = nextInt(inputData, scanPos)
  if gridHeight == 0 and gridWidth == 0:
    break
  var kinds = newSeq[int](gridHeight * gridWidth)
  var twoCount = 0
  var threeCount = 0
  for index in 0 .. gridHeight * gridWidth - 1:
    let cellValue = nextInt(inputData, scanPos)
    kinds[index] = cellValue
    if cellValue == 2:
      twoCount += 1
    elif cellValue == 3:
      threeCount += 1
  var twoCells = newSeq[int](0)
  var threeCells = newSeq[int](0)
  for index in 0 .. kinds.high:
    if kinds[index] == 2:
      twoCells.add index
    elif kinds[index] == 3:
      threeCells.add index
  var answer = 0
  if twoCount == 2 and threeCount == 2:
    answer = solveGrid(gridHeight, gridWidth, kinds, twoCells, threeCells)
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The terminal scan rejects a board without exactly two cells of each color. Those boards print 0. The buffer flushes in large blocks.

## Complexity

Let `S` be the number of frontier states, `W` the board width, and `P` the number of datasets.

| phase | time | space |
|---|---|---|
| early checks | O(H + W) border scan, O(H W) per color | O(H W) |
| greedy bound | O(H W) per order | O(H W) |
| frontier DP | O(H W S) constant-time transitions | O(S + H W) |
| output | one line per dataset | output buffer |

The table shows one pass over the board and a small state map.

| measure | Big O |
|---|---|
| time per dataset | O(H W S) |
| time for P datasets | O(P H W S) |
| space | O(S + H W) |

For a nine-wide board `S` stays in the low thousands, so a solvable dataset runs in a few milliseconds. The border scan and the two reachability searches cost one small pass, and a crossed board answers before the sweep starts. Twenty hard nine-by-nine datasets fit inside the hundred-millisecond limit with room for the judge machine. Enumerating first paths instead is exponential and stalls on boards with no disjoint pair.

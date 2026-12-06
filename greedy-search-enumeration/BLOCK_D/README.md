# BLOCK_D — Blocks (SPOJ)

<https://www.spoj.com/problems/BLOCK_D/>

## Problem

Colored blocks fill a grid. Choosing a block destroys its whole same-color edge-connected group, then blocks fall and empty columns disappear. Report the fewest moves that remove every block, or -1 when that is impossible.

| item | bound |
|---|---|
| test cases | 1 to 10 |
| rows and columns | 1 to 8 each |
| colors | `a` through `e` |
| judge limit | 10000 ms, 1536 MB |

Input starts with the test count. Each case gives the dimensions, then one row string per row. Output is one integer per case.

Sample input:

```
2
5 5
aaaba
aaaba
aaaba
aaaba
aaaba
5 5
bbbbb
baabb
bbbab
bbbaa
aabab
```

Sample output:

```
2
3
```

## Idea

Treat every settled board as a room in a maze and walk it breadth first, like finding the shortest route out of a building. Each move destroys one connected group, so the first empty board reached gives the minimum move count. A hash set of fingerprints stops the walk from revisiting a board.

Two tricks keep the walk cheap. First, a board packs into eight 32-bit words, three bits per cell, so copying and hashing cost a few instructions. Second, a color that drops to a single block can never be removed again, because removal needs two neighbours of the same color. Any move that leaves such a block is dead on arrival and never enters the queue.

The naive version stored every board as a string, rebuilt arrays at every step, and hashed whole strings, so it spent milliseconds per board and could not finish a random 8x8 case.

## Why It Works

1. A settled board has no gaps inside a column, so eight 3-bit lanes per column hold it exactly.
2. A move removes one connected group; gravity within each column is a lane compaction.
3. Empty columns disappear, so the board keeps only nonempty columns, left to right.
4. Mirroring the column order maps a board to a board with the same answer, so only the smaller of the two is stored.
5. A board whose color has one block left can never be cleared, so its subtree is skipped.
6. Breadth-first search reaches every board at its minimum move count, so the first empty board is optimal.

| term | meaning |
|---|---|
| `PackedBoard` | eight columns, three bits per cell |
| `compressColumn` | drops removed lanes and closes the gaps |
| `colorCount` | blocks of each color in the current board |
| `removeMasks` | one 3-bit mask per column for the chosen group |
| `hashTable` | open-addressed fingerprints of settled boards |

A worked trace of the first sample: the `b` column is a group of five, so it can be removed. After gravity and compaction the four `a` columns merge into one group of twenty, and the second move clears the board. Two moves, matching the sample.

## Code

**Board packing.** Three bits per cell allow eight columns of eight cells in eight words.

```nim
const flushBlockBytes = 1 shl 17
const laneMask: uint32 = 7'u32
const packMask: uint32 = 0xFFFFFF'u32

type PackedBoard = array[8, uint32]
```

A color value of zero means an empty cell.
Five colors fit in three bits with room to spare.

**Column compaction.** A 4096-entry table compresses four lanes at a time.

```nim
proc buildCompressTable() =
  for value in 0 .. 4095:
    var packed = 0'u32
    var kept = 0
    for laneIndex in 0 .. 3:
      let laneValue = (uint32(value) shr (3 * laneIndex)) and laneMask
      if laneValue != 0:
        packed = packed or (laneValue shl (3 * kept))
        kept += 1
    compressTable[value] = packed or (uint32(kept) shl 24)

proc compressColumn(value: uint32): uint32 =
  let lowPart = compressTable[int(value and 0xFFF'u32)]
  let highPart = compressTable[int((value shr 12) and 0xFFF'u32)]
  result = (lowPart and packMask) or ((highPart and packMask) shl (3 * int(lowPart shr 24)))
```

The high half shifts up by three times the low half's surviving lane count.
Two table lookups replace a loop over eight cells.

**Search.** Every queued board expands one move per destroyable group.

```nim
proc solveCase(initial: PackedBoard, initialWidth: int): int =
  frontier.setLen 0
  nextFrontier.setLen 0
  frontier.add initial
  discard insertBoard(initial)
  var depth = 0
  while frontier.len > 0:
    for stateIndex in 0 .. frontier.len - 1:
      let state = frontier[stateIndex]
      var width = initialWidth
      while width > 0 and state[width - 1] == 0'u32:
        width -= 1
```

The queue is split into the current frontier and the next one, so the depth is implicit.
A trimmed width skips trailing empty columns.

```nim
        if groupSize < 2:
          continue
        if colorCount[int(groupColor)] - groupSize == 1:
          continue
```

A group of one block can never be chosen.
Leaving exactly one block of a color kills the whole subtree.

```nim
        if nextWidth == 0:
          return depth + 1
        for columnIndex in nextWidth .. 7:
          nextState[columnIndex] = 0'u32
        canonicalize(nextState, nextWidth)
        if insertBoard(nextState):
          nextFrontier.add nextState
```

The first empty board ends the search with the current depth plus one.
`canonicalize` keeps the smaller of a board and its mirror.

**Seen set.** An open-addressed table of 64-bit fingerprints grows when it passes half load.

```nim
proc insertBoard(board: PackedBoard): bool =
  if stateCount * 2 >= hashTable.len:
    growTable()
  let stamp = boardHash(board)
  var slotIndex = int(stamp and hashMask)
  while true:
    let stored = hashTable[slotIndex]
    if stored == 0'u64:
      hashTable[slotIndex] = stamp
      stateCount += 1
      return true
    if stored == stamp:
      return false
    slotIndex = (slotIndex + 1) and int(hashMask)
```

A zero slot means free, so a stored stamp of zero is never produced.
Growing rehashes the stamps instead of the boards, which keeps the table small for small cases.

## Complexity

Let S be the number of settled boards reachable from the case.

| phase | time | space |
|---|---|---|
| pack case | one pass over the grid | one packed board |
| flood fill | one visit per cell | one bitmask plus a stack |
| transitions | one compaction per column per group | one packed board |
| seen set | one fingerprint probe per board | one slot per board |

| measure | Big O |
|---|---|
| time | O(S × groups × columns) |
| space | O(S) slots |

Simulating every card of every board with string keys made the same walk cost milliseconds per board; packed words and the dead-color cut bring a random 8x8 case to about half a second.

# GAME31 — The game of 31 (SPOJ)

<https://www.spoj.com/problems/GAME31/>

## Problem

Players A and B take turns pulling cards from one visible deck with four copies each of values 1 through 6. Each card adds to a shared pile whose sum cannot pass 31, and the last player able to move wins.

Each input line holds zero or more digits naming the cards played so far in turn order, starting with player A. For each line, print those digits, one space, and `A` or `B` for the winner under best play.

The bounds from the statement:

| Item | Bound |
|---|---|
| Deck | 24 cards, four copies each of `1` through `6` |
| Pile limit | sum at most `31` |
| Test lines | multiple lines of `0` to `13` digits each |
| Judge limit | `1000` ms, `50000` B source cap |

Because each card value has five possible remaining counts, the whole game fits in a tiny table.

The sample case:

```
356656
35665
3566
111126666
552525
```

```
356656 B
35665 B
3566 A
111126666 A
552525 A
```

## Idea

Imagine a scoreboard with six slots showing how many `1`s, `2`s, `3`s, `4`s, `5`s, and `6`s remain. Order of play never changes future moves, so the current pile sum and turn follow from those six counts alone.

That gives a bottom-up dynamic programming table over `5^6 = 15625` states, built once before reading input. A naive game-tree search repeats the same card counts over and over, while the table answers every line in one scan.

## Why It Works

1. The sum of all 24 cards is `84`, so remaining counts fix the pile sum as `84 - sum(v * count[v])`.
2. Any state with `playedSum > 31` is unreachable and gets skipped during table setup.
3. Taking card `v` lowers only slot `v` by one, reducing `stateIndex` by `5^(v - 1)`.
4. Because every move drops `stateIndex`, iterating `stateIndex` from `0` to `15624` computes every child state first.
5. A state is winning (`1`) when some legal card leads to a losing child state (`0`).
6. At the end of a line, player A wins when `currentPlayerWins[stateIndex]` differs from `turnBit`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `CardStrides` | base-5 weights `[0, 1, 5, 25, 125, 625, 3125]` |
| `FullDeckState` | `15624`, encoding four copies of every card |
| `currentPlayerWins[stateIndex]` | `1` if the player to move forces a win, else `0` |
| `turnBit` | `0` when player A moves next, `1` for player B |

These four values turn each card into one subtraction and one XOR.

A script-traced worked example from `gen.py` for sample line `3566`:

```
move 1: A plays 3 -> sum=3, left=[4, 4, 3, 4, 4, 4], idx=15599
move 2: B plays 5 -> sum=8, left=[4, 4, 3, 4, 3, 4], idx=14974
move 3: A plays 6 -> sum=14, left=[4, 4, 3, 4, 3, 3], idx=11849
move 4: B plays 6 -> sum=20, left=[4, 4, 3, 4, 3, 2], idx=8724
next=A, currentPlayerWins=1, winner=A
winning replies for A: [4]
```

After four moves, `turnBit` is `0` and `currentPlayerWins[8724]` is `1`, so the output is `3566 A`.

## Code

**Table setup.** This routine fills `currentPlayerWins` for every reachable state in rising base-5 order.

```nim
proc buildWinTable() =
  var cardCounts: array[MaxCardValue + 1, int]
  for stateIndex in 0 ..< StateCount:
    var remainingCode = stateIndex
    var playedSum = TotalCardSum
    for cardValue in 1 .. MaxCardValue:
      let countLeft = remainingCode mod 5
      remainingCode = remainingCode div 5
      cardCounts[cardValue] = countLeft
      playedSum -= cardValue * countLeft
    if playedSum > TargetSum:
      continue
    var canForceWin: uint8 = 0
    for cardValue in 1 .. MaxCardValue:
      if cardCounts[cardValue] > 0 and playedSum + cardValue <= TargetSum:
        if currentPlayerWins[stateIndex - CardStrides[cardValue]] == 0:
          canForceWin = 1
          break
    currentPlayerWins[stateIndex] = canForceWin
```

The outer loop runs `15625` times and skips states above `31`, leaving `3551` active states. Checking `cardCounts[cardValue] > 0` before subtracting `CardStrides[cardValue]` stops base-5 borrows into neighboring card slots.

**Winner output.** This helper appends the space, winner letter, and newline for one finished line.

```nim
proc emitWinner(stateIndex: int, turnBit: int) =
  if outputLen + 3 > OutputChunkBytes:
    flushOutput()
  outputBuffer[outputLen] = ' '
  if currentPlayerWins[stateIndex] != uint8(turnBit):
    outputBuffer[outputLen + 1] = 'A'
  else:
    outputBuffer[outputLen + 1] = 'B'
  outputBuffer[outputLen + 2] = '\n'
  outputLen += 3
```

Flushing ahead of a three-byte write keeps `outputBuffer` inside its fixed 256 KiB bound. Comparing `currentPlayerWins[stateIndex]` with `turnBit` handles both even and odd move counts without branching on players first.

**Streaming loop.** This loop reads fixed 64 KiB chunks, tracks each line, and prints the winner at every newline or EOF.

```nim
proc main() =
  buildWinTable()
  var stateIndex = FullDeckState
  var turnBit = 0
  var lineOpen = false
  while true:
    let bytesRead = stdin.readBuffer(addr inputBuffer[0], InputChunkBytes)
    if bytesRead <= 0:
      break
    for byteIndex in 0 ..< bytesRead:
      let ch = inputBuffer[byteIndex]
      if ch >= '1' and ch <= '6':
        let cardValue = ord(ch) - ord('0')
        stateIndex -= CardStrides[cardValue]
        turnBit = turnBit xor 1
        lineOpen = true
        if outputLen >= OutputChunkBytes:
          flushOutput()
        outputBuffer[outputLen] = ch
        inc outputLen
      elif ch == '\n':
        emitWinner(stateIndex, turnBit)
        stateIndex = FullDeckState
        turnBit = 0
        lineOpen = false
      elif ch == '\r' or ch == ' ' or ch == '\t':
        lineOpen = true
  if lineOpen:
    emitWinner(stateIndex, turnBit)
  flushOutput()
```

Tracking `lineOpen` handles empty lines as zero-move games and flushes a final line that lacks a trailing newline. Keeping `stateIndex` and `turnBit` outside the chunk loop handles games split across 64 KiB read boundaries.

## Complexity

Let `L` be total input bytes and `S = 5^6 = 15625` be the state table size.

| Phase | Time | Space |
|---|---|---|
| Table build | `6` checks across `S` states | `15625` bytes |
| Input read | one pass over `L` bytes | `64` KiB chunk buffer |
| Line lookup | one subtraction and XOR per digit | `2` integers |
| Output write | buffered `256` KiB block writes | `256` KiB buffer |

Table cost is constant, so runtime scales only with input bytes.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(S + L)` |
| Space | `O(S)` |

Naive search re-explores shared move orders up to depth `13` on every line, whereas precomputation answers each line in linear scan time.

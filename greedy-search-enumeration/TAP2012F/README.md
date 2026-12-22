# TAP2012F — Fixture (SPOJ)

Problem: <https://www.spoj.com/problems/TAP2012F/>

## Problem

A chess tournament plays one match at a time between two distinct competitors numbered `1` through `N`. Every competitor except competitor `1` gives their chronological list of rivals, and competitor `1`'s lost list is uniquely fixed by those lists.

Each test case spans two lines. Line one gives `N`. Line two gives `N - 1` strings `L_2` through `L_N`, ending with `-1` after the last case.

Print one line per test case with competitor `1`'s chronological list of rivals.

The table below summarizes the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Competitors `N` | `2 <= N <= 9` |
| List length `\|L_i\|` | `1 <= \|L_i\| <= 100` |
| Allowed digits in `L_i` | `1 .. N`, excluding `i` |
| Occurrences of `1` | At least one across all lists |
| Uniqueness | Exactly one valid list for `1` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Each test case contains at most `800` input rival characters across `8` lists.

Sample input:

```text
4
314 142 321
9
31 412 513 614 715 816 917 18
4
11111111111111111111111111111 4 3
-1
```

Sample output:

```text
324
98765432
22222222222222222222222222222
```

## Idea

Think of each rival list as a face-down deck where you can play only the top card. When two players show each other's number, remove both cards as a completed match. When a player shows `1`, play that match and record the player.

The algorithm is event-driven greedy match elimination using two stacks (`pairStack` for mutual pairs and `oneStack` for matches against `1`). Every character in the input lists is popped once, so each match runs in `O(1)` time. A naive backtracking search tries permutations of ready matches and wastes exponential work on interleavings.

Read the fronts, pop ready pairs, emit the unique `1`-matches, and finish in one linear pass.

## Why It Works

1. A match between `u` and `v` (`u, v >= 2`) needs both players to show each other at their fronts.
2. In any valid completion, a ready mutual pair `(u, v)` can move first without changing competitor `1`'s list.
3. Suppose two different players `u` and `v` both show `1` at their fronts in the same reachable state.
4. Moving the later match `(1, v)` ahead of `(1, u)` keeps every other player's list intact while swapping `u` and `v` in competitor `1`'s list.
5. That swap creates two distinct lists for competitor `1`, which contradicts uniqueness.
6. Therefore, at most one player shows `1` at any step, and playing it immediately fixes the next character of the unique answer.
7. Repeating until both stacks empty consumes every list and builds the unique rival list for competitor `1`.

The table below lists the state rules used during elimination.

| Symbol | Role |
| :--- | :--- |
| `readPositions[player]` | Index of the next unread rival for `player` |
| `pairLeft`, `pairRight` | Mutual ready matches `(u, v)` with `u, v >= 2` |
| `oneStack` | Players whose current front rival is `1` |
| `rivalLists[player]` | Zero-based rival digits stored as `uint8` |

Each pointer advances strictly forward, so no match is processed twice.

The table below traces the first sample (`4`, `314 142 321`).

| Step | Front of `2` | Front of `3` | Front of `4` | Action | Output so far |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 3 | 1 | 3 | Play (1, 3) | 3 |
| 2 | 3 | 4 | 3 | Play (3, 4) | 3 |
| 3 | 3 | 2 | 2 | Play (2, 3) | 3 |
| 4 | 1 | - | 2 | Play (1, 2) | 32 |
| 5 | 4 | - | 2 | Play (2, 4) | 32 |
| 6 | - | - | 1 | Play (1, 4) | 324 |

Every list ends empty after six matches, producing `324`.

## Code

Fixed-size buffers and global state avoid heap allocation during the entire run.

```nim
const
  MaxPlayers = 9
  MaxListLength = 100
  MaxPairsCapacity = 512
  MaxOneCapacity = 1024
  InputBufferSize = 1 shl 18
  OutputBufferSize = 1 shl 18
  FlushReserveBytes = 1024
  ZeroDigitCode = 48

var
  rivalLists: array[MaxPlayers + 1, array[MaxListLength + 1, uint8]]
  listLengths: array[MaxPlayers + 1, int]
  readPositions: array[MaxPlayers + 1, int]
  pairLeft: array[MaxPairsCapacity, int]
  pairRight: array[MaxPairsCapacity, int]
  pairTop: int
  oneStack: array[MaxOneCapacity, int]
  oneTop: int
  inputBuf: array[InputBufferSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufferSize, char]
  outputPos: int
```

Static arrays hold at most `9` players and `100` rivals per list. `InputBufferSize` and `OutputBufferSize` allocate `256 KiB` blocks for bulk I/O. Space cost is `O(1)`.

Buffered input reads bytes in bulk chunks and parses integers and rival strings directly.

```nim
proc readByte(targetChar: var char): bool =
  if inputPos >= inputLen:
    inputPos = 0
    inputLen = readBuffer(stdin, addr inputBuf[0], InputBufferSize)
    if inputLen <= 0:
      return false
  targetChar = inputBuf[inputPos]
  inc inputPos
  result = true

proc readNextInt(parsedValue: var int): bool =
  var currentChar = '\0'
  while true:
    if not readByte(currentChar):
      return false
    if currentChar > ' ':
      break

  var sign = 1
  if currentChar == '-':
    sign = -1
    if not readByte(currentChar):
      return false
  elif currentChar == '+':
    if not readByte(currentChar):
      return false

  var accumulator = 0
  while currentChar >= '0' and currentChar <= '9':
    accumulator = accumulator * 10 + (ord(currentChar) - ZeroDigitCode)
    if not readByte(currentChar):
      break

  parsedValue = sign * accumulator
  result = true

proc readRivalList(player: int) =
  var currentChar = '\0'
  while true:
    if not readByte(currentChar):
      listLengths[player] = 0
      return
    if currentChar > ' ':
      break

  var lengthCount = 0
  while currentChar > ' ':
    rivalLists[player][lengthCount] = uint8(ord(currentChar) - ZeroDigitCode)
    inc lengthCount
    if not readByte(currentChar):
      break

  listLengths[player] = lengthCount

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0
```

`readByte` refills `inputBuf` only when exhausted, handling tokens that split across chunk boundaries. `readNextInt` preserves negative signs so `-1` terminates input even without a trailing newline. Each input byte is scanned once.

Registering a player's new front pushes at most one ready event.

```nim
proc registerFront(player: int) =
  if readPositions[player] >= listLengths[player]:
    return
  let rival = int(rivalLists[player][readPositions[player]])
  if rival == 1:
    oneStack[oneTop] = player
    inc oneTop
  elif readPositions[rival] < listLengths[rival] and
      int(rivalLists[rival][readPositions[rival]]) == player:
    pairLeft[pairTop] = player
    pairRight[pairTop] = rival
    inc pairTop
```

Checking `readPositions[player] >= listLengths[player]` prevents reads past a finished list. Rival `1` goes onto `oneStack`; any mutual non-`1` pair goes onto `pairLeft` and `pairRight`. Cost is `O(1)`.

The main per-case solver initializes unique starting events and drains both stacks.

```nim
proc solveCase(playerCount: int) =
  pairTop = 0
  oneTop = 0

  for player in 2 .. playerCount:
    readRivalList(player)
    readPositions[player] = 0

  for player in 2 .. playerCount:
    if readPositions[player] < listLengths[player]:
      let rival = int(rivalLists[player][0])
      if rival == 1:
        oneStack[oneTop] = player
        inc oneTop
      elif rival < player and readPositions[rival] < listLengths[rival] and
          int(rivalLists[rival][0]) == player:
        pairLeft[pairTop] = rival
        pairRight[pairTop] = player
        inc pairTop

  if outputPos + FlushReserveBytes >= OutputBufferSize:
    flushOutput()

  while pairTop > 0 or oneTop > 0:
    while pairTop > 0:
      dec pairTop
      let firstPlayer = pairLeft[pairTop]
      let secondPlayer = pairRight[pairTop]
      inc readPositions[firstPlayer]
      inc readPositions[secondPlayer]
      if readPositions[firstPlayer] < listLengths[firstPlayer] and
          readPositions[secondPlayer] < listLengths[secondPlayer] and
          int(rivalLists[firstPlayer][readPositions[firstPlayer]]) == secondPlayer and
          int(rivalLists[secondPlayer][readPositions[secondPlayer]]) == firstPlayer:
        pairLeft[pairTop] = firstPlayer
        pairRight[pairTop] = secondPlayer
        inc pairTop
      else:
        registerFront(firstPlayer)
        registerFront(secondPlayer)
    if oneTop > 0:
      dec oneTop
      let rivalPlayer = oneStack[oneTop]
      outputBuf[outputPos] = char(ZeroDigitCode + rivalPlayer)
      inc outputPos
      inc readPositions[rivalPlayer]
      registerFront(rivalPlayer)

  outputBuf[outputPos] = '\n'
  inc outputPos
```

The `rival < player` guard during initialization pushes each starting mutual pair once instead of twice. The rematch check inside the inner loop prevents pushing consecutive games between the same two players twice. Flushing when fewer than `1024` bytes remain guarantees room for any `786`-character answer line plus newline.

The driver loops until `-1` and performs the final flush.

```nim
proc solveAll() =
  var playerCount = 0
  while readNextInt(playerCount):
    if playerCount < 0:
      break
    solveCase(playerCount)
  flushOutput()

solveAll()
```

The final `flushOutput` writes any remaining buffered lines before exit.

## Complexity

Let `S = sum |L_i| <= 800` be the total rival characters in one case. Let `T` be the test case count.

The table below gives time and space cost per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(S)` | `O(1)` |
| Initial event setup | `O(N)` | `O(1)` |
| Match elimination | `O(S)` | `O(1)` |
| Buffered output | `O(\|L_1\|)` | `O(1)` |
| Total per test case | `O(S)` | `O(1)` |
| Full input stream | `O(sum S)` | `O(1)` |

Total memory stays fixed because the two I/O buffers and player tables have constant bounds.

A naive backtracking solver can branch exponentially on orderings of non-`1` matches, whereas event-driven elimination visits each character once.

Each test case runs in strict linear time with constant working memory.

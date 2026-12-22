# TMBOX — The Turing Music Box (SPOJ)

https://www.spoj.com/problems/TMBOX/

## Problem

Design a deterministic Turing machine (a state table with a movable tape head) that plays unknown music written on its tape. Each head move emits one sound: `da` moves right, `di` moves left, and `um` stays in place.

Your program takes no input and prints transition rules of the form `S1 C1 S2 C2 M`. States `S1` and `S2` range from `0` to `999`, and `C1` and `C2` are two-word symbols from `{da, di, um, sh}`.

A test tape holds at most `500` consecutive non-silent cells surrounded by `shsh`, with the head on the leftmost sound cell. The score for a tune of `n` notes is `max(0, n - d)`. Here `d` is the edit distance (insertions, deletions, and replacements) between played and required notes.

The table below lists the problem limits.

| Constraint | Value |
|---|---|
| States | `0..999` (1,000 total) |
| Alphabet | 16 pairs from `{da, di, um, sh}` |
| Max tune length | 500 cells (1,000 notes) |
| Time limit | 17 s |
| Memory limit | 1,536 MB |
| Source limit | 50,000 B |

These limits bound the state table size and keep every tune finite.

Sample rules:

```text
000 dada 000 dada da
000 umda 000 dada da
000 shsh 000 shsh da
000 didi 001 didi di
001 dada 002 didi di
```

Sample evaluation:

```text
Music: da da|da da|da da|di di|um um
Plays: da da da di di
Score: 5

Music: um da|um da|um da|da um|di di
Plays: da da da
Score: 3

Total: 5 + 3 = 8 points
```

## Idea

Think of the state ID as a tiny sheet-music buffer held inside the player's head while walking right across the tape. On each rightward step to read a cell, the mandatory `da` move plays the oldest buffered note. The cell's two new notes go onto the back of the queue.

The machine stores a queue of up to five arbitrary notes, six-note `{da, um}` queues, and an extra `da` counter up to `494`. It marks visited cells with `umsh` (normal) or `dish` (all-`di` run) so end-of-tape draining never re-reads an original cell.

A naive one-state scanner emits one `da` per cell and misses `di`, `um`, and buffered tail notes. Buffering notes in states, draining `um` in place, and counting extra `da` notes recovers exact playback on `all-da` and `da`/`um` tunes.

## Why It Works

1. **Monotonic reading prevents loops.** Every transition on a sound symbol overwrites that cell with `umsh`, `dish`, or a half-read marker (`shda`, `shdi`, `shum`). No rule ever writes a sound symbol back, so the number of unread cells strictly drops.
2. **State `000` handles leading `um`.** On an empty queue with leading `um`, the machine emits `um` and writes `sh` plus the second note. Next step it plays the second note and replaces the cell with `umsh` after stepping right.
3. **Leading `um` drains without touching the tape.** Any non-empty queue starting with `um` emits `um`, leaves the current cell intact, and pops `um` in place.
4. **Overflow drops `di` before `da` or `um`.** Reading a cell adds two notes and stepping right consumes one. When the queue exceeds the state table, dropping a `di` first preserves the notes aligned with rightward motion.
5. **The extra `da` counter reaches `500` cells.** From the six-`da` state, consecutive `dada` cells increment a `494`-state counter (`extraDaStates`). At the right blank (`shsh`), the counter counts down to emit all remaining `da` notes for a perfect `1,000/1,000` score.
6. **The `dish` marker handles all-`di` runs with zero counter states.** Pure `di` prefixes mark cells as `dish`. At `shsh`, the machine rewinds across all `k` `dish` cells emitting `k` `di` notes. That turns `da^k` into `da^k di^k` for the optimal `50%` score.

The table below maps each tape marker symbol to its role.

| Symbol | Role |
|---|---|
| `shsh` | Untouched blank cell outside the tune |
| `umsh` | Completed cell behind the head |
| `dish` | Completed cell in a pure-`di` prefix for rewind |
| `shda`, `shdi`, `shum` | Cell whose first `um` note was already played |
| `dash` | Finished `umum` cell waiting for a rightward step |

Using distinct markers keeps end-of-tape draining strictly separated from reading unread sound cells.

The table below traces the first sample tune (`da da|da da|da da|di di|um um`, `10` notes) step by step.

| Step | State | Head | Read | Write | Move | Next |
|---|---|---|---|---|---|---|
| 1 | `000` | 0 | `dada` | `umsh` | `da` | `001` |
| 2 | `001` | 1 | `dada` | `umsh` | `da` | `002` |
| 3 | `002` | 2 | `dada` | `umsh` | `da` | `003` |
| 4 | `003` | 3 | `didi` | `umsh` | `da` | `021` |
| 5 | `021` | 4 | `umum` | `umsh` | `da` | `068` |
| 6 | `068` | 5 | `shsh` | `shsh` | `da` | `199` |
| 7 | `199` | 6 | `shsh` | `shsh` | `di` | `230` |
| 8 | `230` | 5 | `shsh` | `shsh` | `di` | `324` |
| 9 | `324` | 4 | `umsh` | `umsh` | `um` | `243` |
| 10 | `243` | 4 | `umsh` | `umsh` | `um` | `000` |
| 11 | `000` | 4 | `umsh` | — | HALT | — |

The played notes are `da da da da da da di di um um`, scoring `10` out of `10` with edit distance `0`.

## Code

Block 1: buffered output writer. Each rule appends three-digit states and two-word symbols into `outputBuffer`, flushing in `256 KiB` blocks (`flushBlockBytes`).

```nim
proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendState(stateId: int) =
  let hundreds = stateId div 100
  let rem = stateId mod 100
  let tens = rem div 10
  let units = rem mod 10
  outputBuffer.add chr(firstDigitValue + hundreds)
  outputBuffer.add chr(firstDigitValue + tens)
  outputBuffer.add chr(firstDigitValue + units)

proc appendSymbol(symId: int) =
  outputBuffer.add noteWords[symId div 4]
  outputBuffer.add noteWords[symId mod 4]
```

Using `firstDigitValue` (`48`) formats states `000..999` with zero string allocation.

Block 2: bijective base-4 queue key and state registration. Every queue tuple of length `0..6` maps to a unique index in `0..4095`.

```nim
proc computeQueueKey(items: array[maxQueueLen, int], itemCount: int): int =
  var key = 0
  for i in 0 ..< itemCount:
    key = key * 4 + (items[i] + 1)
  return key

proc registerQueueState(items: array[maxQueueLen, int], itemCount: int) =
  let key = computeQueueKey(items, itemCount)
  if queueToState[key] >= 0:
    return
  let sid = stateCount
  stateCount += 1
  queueToState[key] = sid
  stateKinds[sid] = 0
  queueLens[sid] = itemCount
  for i in 0 ..< itemCount:
    queueLists[sid][i] = items[i]
```

Because `items[i] + 1` is in `1..3`, leading `da` notes never collapse to zero.

Block 3: queue normalization on overflow. When pushing two notes leaves a queue outside the state table, `normalizeQueue` drops the first `di` (or front note) until a valid state appears.

```nim
proc normalizeQueue(rawItems: var array[maxQueueLen, int], rawLen: int): int =
  var curLen = rawLen
  while true:
    if curLen <= binaryCap:
      let key = computeQueueKey(rawItems, curLen)
      if queueToState[key] >= 0:
        return queueToState[key]
    var dropPos = -1
    for i in 0 ..< curLen:
      if rawItems[i] == noteDi:
        dropPos = i
        break
    if dropPos < 0:
      dropPos = 0
    for i in dropPos ..< (curLen - 1):
      rawItems[i] = rawItems[i + 1]
    curLen -= 1
```

This loop executes at most three times per transition because `rawLen` is at most `7`.

Block 4: transition rules for state `000`, non-empty queues, and the extra `da` counter.

```nim
  emitRule(0, symbolShum, 0, symbolDash, noteUm)
  emitRule(0, symbolShda, 0, symbolUmsh, noteDa)
  emitRule(0, symbolShdi, 0, symbolUmsh, noteDa)
  emitRule(0, symbolDash, 0, symbolUmsh, noteDa)
  emitRule(0, symbolDish, 0, symbolDish, noteDi)
  for firstNote in 0 .. 2:
    for secondNote in 0 .. 2:
      let symId = firstNote * 4 + secondNote
      if firstNote == noteUm:
        emitRule(0, symId, 0, noteSh * 4 + secondNote, noteUm)
      else:
        let writeSym = if symId == symbolDidi: symbolDish else: symbolUmsh
        workItems[0] = secondNote
        let nextState = queueToState[computeQueueKey(workItems, 1)]
        emitRule(0, symId, nextState, writeSym, noteDa)
```

State `000` has no rule for `shsh` or `umsh`, so it halts cleanly once all work finishes.

```nim
  for extraVal in 1 .. maxExtraDa:
    let sid = extraDaStates[extraVal]
    let prevState = extraDaStates[extraVal - 1]
    let nextState = if extraVal < maxExtraDa: extraDaStates[extraVal + 1] else: sid
    emitRule(sid, symbolShsh, prevState, symbolShsh, noteDa)
    emitRule(sid, symbolUmsh, prevState, symbolUmsh, noteDa)
    emitRule(sid, symbolDish, prevState, symbolDish, noteDa)
    emitRule(sid, symbolDada, nextState, symbolUmsh, noteDa)
    for firstNote in 0 .. 2:
      for secondNote in 0 .. 2:
        let symId = firstNote * 4 + secondNote
        if symId == symbolDada:
          continue
        if firstNote == noteDa or secondNote == noteDa:
          emitRule(sid, symId, sid, symbolUmsh, noteDa)
        else:
          emitRule(sid, symId, prevState, symbolUmsh, noteDa)
```

The counter keeps `extraVal` steady on cells with one `da` and decrements on cells with zero `da` notes.

## Complexity

Let `S` be the emitted state count (`922`) and `A` be the alphabet size (`16`). Let `K` be the cell count of a tune (`K <= 500`). The table below lists time and space by phase.

| Phase | Time | Space |
|---|---|---|
| State table generation | `O(S * A)` | `O(4^binaryCap + maxExtraDa)` |
| Emitting all rules | `O(S * A)` | `O(flushBlockBytes)` |
| Executing one tune | `O(K)` | `O(K)` tape cells |
| Total (generator) | `O(1)` (`11,678` rules) | `O(1)` |

Both generator runtime and emitted rule count stay bounded by constants (`S <= 1,000`, `A = 16`). A brute-force search over all `16^(16 * S)` transition tables is infeasible. This queue-plus-counter construction emits a deterministic `922`-state machine in one linear pass.

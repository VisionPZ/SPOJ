# ZZPERM — Zig-Zag Permutation (SPOJ)

<https://www.spoj.com/problems/ZZPERM/>

## Problem

List the zig-zag arrangements of a sorted word in lexicographic order, keeping only ranks divisible by D, then print the total number of arrangements.

Input runs to EOF. Each case has a word of 'a' to 'j' with at most 64 letters and a positive integer D. Output the selected words, then the total, then an empty line.

| Item | Bound |
|---|---|
| Word length | at most 64 letters |
| Alphabet size | 10 letters, 'a' to 'j' |
| Selected lines per case | at most 365 |
| Judge limit | 1.516 s, 1536 MB |

The small alphabet makes memoized counting practical.

The sample case:

```
j 1
abc 2
aaabc 1
aaabb 2
aaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbcccdd 123456
```

```
j
1

bac
cab
4

abaca
acaba
2

1

babacbcabacabadabababababababababadab
213216

```

## Idea

Count whole blocks before writing a single word. Like opening a book at a chosen page, skip prefixes by counting how many words they contain.

Use memoized dynamic programming on remaining letter counts, the last letter, and the required comparison. Then build the requested word one letter at a time. Each count step tries at most 10 letters. Enumerating every word would explode for long inputs.

Rank selection turns a large output set into a few counted paths.

## Why It Works

1. A zig-zag word alternates strict rises and falls after the first comparison.
2. A completion depends only on remaining counts, last letter, and next comparison.
3. Lexicographic order groups words by prefix, so a block count skips that prefix.
4. `encodeCounts` packs ten counts into one key, and each state is counted once.

The counting terms:

| Term | Meaning |
|---|---|
| `letterCounts` | remaining copies of each of ten letters |
| `countCompletions` | valid tails from one state |
| `blockCount` | completions sharing the current prefix letter |
| `totalWords` | sum of the first-letter blocks |

Every block count is exact, so rank arithmetic cannot drift.

A worked example:

```
word = abc       D = 2
first letter a: 1 completion  -> ranks 1
first letter b: 2 completions -> ranks 2, 3
first letter c: 1 completion  -> rank 4
total words = 4, chosen ranks 2 and 4 -> bac, cab

```

The trace matches the sample words bac and cab, plus the total of 4.

## Code

**Memo table.** Keys pack counts and state; linear probing stores cached counts.

```nim
proc hashSlot(key: uint64, state: int): int =
  var mixed = key xor uint64(state)
  mixed = mixed xor (mixed shr 33)
  mixed = mixed * 0xff51afd7ed558ccd'u64
  mixed = mixed xor (mixed shr 33)
  mixed = mixed * 0xc4ceb9fe1a85ec53'u64
  mixed = mixed xor (mixed shr 33)
  return int(mixed and uint64(memoMask))

proc memoGet(key: uint64, state: int, stored: var uint64): bool =
  var slot = hashSlot(key, state)
  while memoStates[slot] != 0'u8:
    if memoStates[slot] == uint8(state + 1) and memoKeys[slot] == key:
      stored = memoValues[slot]
      return true
    slot = (slot + 1) and memoMask
  return false

proc memoSet(key: uint64, state: int, value: uint64) =
  var slot = hashSlot(key, state)
  while memoStates[slot] != 0'u8 and
        not (memoStates[slot] == uint8(state + 1) and memoKeys[slot] == key):
    slot = (slot + 1) and memoMask
  memoStates[slot] = uint8(state + 1)
  memoKeys[slot] = key
  memoValues[slot] = value

proc encodeCounts(): uint64 =
  var key = 0'u64
  var place = 1'u64
  for letter in 0 ..< alphabetSize:
    key = key + uint64(letterCounts[letter]) * place
    place = place * countBase
  return key
```

`memoSlotCount` is a power of two. `hashSlot` mixes the key; `memoGet` and `memoSet` probe forward. `countBase` exceeds every letter count.

**Counting tails.** The recursion adds one valid continuation per available letter.

```nim
proc countCompletions(remaining: int, lastLetter: int, nextMustRise: int): uint64 =
  if remaining == 0: return 1'u64
  let key = encodeCounts()
  let state = lastLetter * 2 + nextMustRise
  var stored = 0'u64
  if memoGet(key, state, stored): return stored
  var total = 0'u64
  for letter in 0 ..< alphabetSize:
    if letterCounts[letter] > 0:
      let allowed = (nextMustRise == 1 and letter > lastLetter) or
                    (nextMustRise == 0 and letter < lastLetter)
      if allowed:
        letterCounts[letter] -= 1
        total = total + countCompletions(remaining - 1, letter, 1 - nextMustRise)
        letterCounts[letter] += 1
  memoSet(key, state, total)
  return total

proc countAfterFirst(firstLetter: int, remaining: int): uint64 =
  if remaining == 0: return 1'u64
  var total = 0'u64
  for letter in 0 ..< alphabetSize:
    if letterCounts[letter] > 0:
      if letter > firstLetter:
        letterCounts[letter] -= 1
        total = total + countCompletions(remaining - 1, letter, 0)
        letterCounts[letter] += 1
      elif letter < firstLetter:
        letterCounts[letter] -= 1
        total = total + countCompletions(remaining - 1, letter, 1)
        letterCounts[letter] += 1
  return total

proc totalZigzags(): uint64 =
  if lettersRemaining == 1: return 1'u64
  var total = 0'u64
  for letter in 0 ..< alphabetSize:
    if letterCounts[letter] > 0:
      letterCounts[letter] -= 1
      total = total + countAfterFirst(letter, lettersRemaining - 1)
      letterCounts[letter] += 1
  return total
```

`countCompletions` flips `nextMustRise` after each step. `countAfterFirst` fixes the second comparison. `totalZigzags` sums the first-letter blocks.

**Rank construction.** Each chosen letter is the first one whose block holds the rank.

```nim
proc kthWord(requestedRank: uint64, wordLength: int): string =
  var rank = requestedRank
  var wordResult = ""
  var lastLetter = -1
  var nextMustRise = 1
  for position in 0 ..< wordLength:
    var chosen = -1
    if position == 0:
      for letter in 0 ..< alphabetSize:
        if letterCounts[letter] > 0:
          letterCounts[letter] -= 1
          let blockCount = countAfterFirst(letter, wordLength - 1)
          if rank > blockCount:
            rank = rank - blockCount
            letterCounts[letter] += 1
          else:
            chosen = letter
            break
    elif position == 1:
      let remainingAfter = wordLength - 2
      for letter in 0 ..< alphabetSize:
        if letterCounts[letter] > 0 and letter != lastLetter:
          letterCounts[letter] -= 1
          let risingAfterwards = if letter > lastLetter: 0 else: 1
          let blockCount = if remainingAfter == 0: 1'u64
                           else: countCompletions(remainingAfter, letter, risingAfterwards)
          if rank > blockCount:
            rank = rank - blockCount
            letterCounts[letter] += 1
          else:
            chosen = letter
            nextMustRise = risingAfterwards
            break
    else:
      let remainingAfter = wordLength - position - 1
      for letter in 0 ..< alphabetSize:
        if letterCounts[letter] > 0:
          let allowed = (nextMustRise == 1 and letter > lastLetter) or
                        (nextMustRise == 0 and letter < lastLetter)
          if allowed:
            letterCounts[letter] -= 1
            let blockCount = if remainingAfter == 0: 1'u64
                             else: countCompletions(remainingAfter, letter, 1 - nextMustRise)
            if rank > blockCount:
              rank = rank - blockCount
              letterCounts[letter] += 1
            else:
              chosen = letter
              nextMustRise = 1 - nextMustRise
              break
    wordResult.add char(ord('a') + chosen)
    lastLetter = chosen
  return wordResult
```

`blockCount` bounds the current prefix. When the rank falls inside it, the program keeps that letter. Otherwise it subtracts the block and tries the next letter.

**Driver.** The program reads cases until EOF and emits selected ranks.

```nim
while scanPos < inputData.len:
  let word = nextToken(inputData, scanPos)
  if word.len == 0: break
  let divisor = nextInt(inputData, scanPos)
  memoStates = repeat(0'u8, memoSlotCount)
  for letterIndex in 0 ..< alphabetSize:
    letterCounts[letterIndex] = 0
  for letter in word:
    letterCounts[int(letter) - 97] += 1
  lettersRemaining = word.len
  let totalWords = totalZigzags()
  for letterIndex in 0 ..< alphabetSize:
    letterCounts[letterIndex] = 0
  for letter in word:
    letterCounts[int(letter) - 97] += 1
  var multiple = uint64(divisor)
  while multiple <= totalWords:
    appendOutput(kthWord(multiple, word.len))
    outputBuffer.add '\n'
    for letterIndex in 0 ..< alphabetSize:
      letterCounts[letterIndex] = 0
    for letter in word:
      letterCounts[int(letter) - 97] += 1
    multiple = multiple + uint64(divisor)
  appendOutput($totalWords)
  outputBuffer.add '\n'
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

`memoStates` is cleared once per case, not per rank. Counts are rebuilt before each `kthWord` call. Each case ends with an empty line.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass to EOF | input bytes |
| Counting | up to 10 branches per new state | memo slots |
| Rank selection | one counted branch per position | one word |
| Output | one write per block | 256 KiB |

Counting dominates, and the memo table bounds its repeated work.

| Measure | Big O |
|---|---|
| Time per case | O(states × 10 + selected × length) |
| Space per case | O(memo slots + word length) |

Enumerating and sorting every arrangement cost proportional to the total count, not to the small selected set.

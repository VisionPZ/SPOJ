{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const alphabetSize = 10
const countBase = 65'u64
const memoSlotCount = 1 shl 22
const memoMask = memoSlotCount - 1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[startPos ..< pos]

var memoKeys = repeat(0'u64, memoSlotCount)
var memoValues = repeat(0'u64, memoSlotCount)
var memoStates = repeat(0'u8, memoSlotCount)
var letterCounts: array[alphabetSize, int]
var lettersRemaining = 0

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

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

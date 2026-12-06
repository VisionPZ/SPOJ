{.push checks: off.}
{.passC: "-O3".}

import sequtils
import strutils
import tables

const flushBlockBytes = 1 shl 17
const alphabetSize = 26
const moduloBase = 10007
const moduloBase32 = int32(moduloBase)
const firstLetterCode = 65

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and (data[pos] < 'A' or data[pos] > 'Z'):
    pos += 1
  result = ""
  while pos < data.len and data[pos] >= 'A' and data[pos] <= 'Z':
    result.add data[pos]
    pos += 1

proc hasDigits(data: string, pos: int): bool =
  var cursor = pos
  while cursor < data.len:
    if data[cursor] >= '0' and data[cursor] <= '9':
      return true
    cursor += 1
  return false

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc powerModulo(base, exponent: int): int =
  var current = base mod moduloBase
  var remaining = exponent
  result = 1
  while remaining > 0:
    if (remaining and 1) != 0:
      result = (result * current) mod moduloBase
    current = (current * current) mod moduloBase
    remaining = remaining shr 1

proc inverseModulo(value: int): int =
  return powerModulo(value, moduloBase - 2)

proc berlekampMassey(sequence: seq[int]): seq[int] =
  let termCount = sequence.len
  var current = newSeq[int](termCount + 1)
  var previous = newSeq[int](termCount + 1)
  current[0] = 1
  previous[0] = 1
  var order = 0
  var shift = 1
  var lastDiscrepancy = 1
  for index in 0 .. termCount - 1:
    var discrepancy = sequence[index]
    for step in 1 .. order:
      discrepancy = (discrepancy + current[step] * sequence[index - step]) mod moduloBase
    if discrepancy == 0:
      shift += 1
      continue
    let factor = (discrepancy * inverseModulo(lastDiscrepancy)) mod moduloBase
    var saved = current
    if current.len < previous.len + shift:
      current.setLen(previous.len + shift)
    for step in 0 .. previous.len - 1:
      let position = step + shift
      current[position] = (current[position] - factor * previous[step]) mod moduloBase
      if current[position] < 0:
        current[position] += moduloBase
    if 2 * order <= index:
      order = index + 1 - order
      previous = saved
      lastDiscrepancy = discrepancy
      shift = 1
    else:
      shift += 1
  result = newSeq[int](order)
  for step in 1 .. order:
    var value = -current[step] mod moduloBase
    if value < 0:
      value += moduloBase
    result[step - 1] = value

proc combine(left, right, recurrence: seq[int]): seq[int] =
  let order = recurrence.len
  var temporary = newSeq[int64](2 * order - 1)
  for leftIndex in 0 .. order - 1:
    let leftValue = left[leftIndex]
    if leftValue == 0:
      continue
    for rightIndex in 0 .. order - 1:
      temporary[leftIndex + rightIndex] += int64(leftValue) * int64(right[rightIndex])
  for degree in countdown(2 * order - 2, order):
    let coefficient = temporary[degree] mod int64(moduloBase)
    if coefficient == 0:
      continue
    for step in 0 .. order - 1:
      temporary[degree - 1 - step] += coefficient * int64(recurrence[step])
  result = newSeq[int](order)
  for index in 0 .. order - 1:
    result[index] = int(temporary[index] mod int64(moduloBase))

proc linearTerm(sequence: seq[int], recurrence: seq[int], n: int): int =
  let order = recurrence.len
  if n < sequence.len:
    return sequence[n]
  var coefficients = newSeq[int](order)
  coefficients[0] = 1
  var base = newSeq[int](order)
  if order == 1:
    base[0] = recurrence[0]
  else:
    base[1] = 1
  var remaining = n
  while remaining > 0:
    if (remaining and 1) != 0:
      coefficients = combine(coefficients, base, recurrence)
    remaining = remaining shr 1
    if remaining > 0:
      base = combine(base, base, recurrence)
  var total = 0'i64
  for index in 0 .. order - 1:
    total += int64(coefficients[index]) * int64(sequence[index])
  return int(total mod int64(moduloBase))

proc sortedUnique(words: seq[string]): seq[string] =
  for word in words:
    var position = 0
    while position < result.len and result[position] < word:
      position += 1
    if position < result.len and result[position] == word:
      continue
    result.setLen(result.len + 1)
    for index in countdown(result.len - 1, position + 1):
      result[index] = result[index - 1]
    result[position] = word

type
  CachedModel = tuple[sequence: seq[int], recurrence: seq[int]]

proc buildModel(words: seq[string], key: string, cache: var Table[string, CachedModel]): CachedModel =
  if cache.hasKey(key):
    return cache[key]
  var transitionTable: seq[seq[int]] = @[]
  var failLinks: seq[int] = @[]
  var wordEnds: seq[bool] = @[]
  transitionTable.add repeat(-1, alphabetSize)
  failLinks.add 0
  wordEnds.add false
  for knownWord in words:
    var nodeIndex = 0
    for character in knownWord:
      let letterIndex = int(character) - firstLetterCode
      if transitionTable[nodeIndex][letterIndex] == -1:
        transitionTable[nodeIndex][letterIndex] = transitionTable.len
        transitionTable.add repeat(-1, alphabetSize)
        failLinks.add 0
        wordEnds.add false
      nodeIndex = transitionTable[nodeIndex][letterIndex]
    wordEnds[nodeIndex] = true
  var automatonQueue: seq[int] = @[]
  for letterIndex in 0 .. alphabetSize - 1:
    let childNode = transitionTable[0][letterIndex]
    if childNode == -1:
      transitionTable[0][letterIndex] = 0
    else:
      failLinks[childNode] = 0
      automatonQueue.add childNode
  var queueFront = 0
  while queueFront < automatonQueue.len:
    let nodeIndex = automatonQueue[queueFront]
    queueFront += 1
    if wordEnds[failLinks[nodeIndex]]:
      wordEnds[nodeIndex] = true
    for letterIndex in 0 .. alphabetSize - 1:
      let childNode = transitionTable[nodeIndex][letterIndex]
      if childNode == -1:
        transitionTable[nodeIndex][letterIndex] = transitionTable[failLinks[nodeIndex]][letterIndex]
      else:
        failLinks[childNode] = transitionTable[failLinks[nodeIndex]][letterIndex]
        automatonQueue.add childNode
  var compactIndex = newSeq[int](transitionTable.len)
  var stateCount = 0
  for stateIndex in 0 .. transitionTable.len - 1:
    if wordEnds[stateIndex]:
      compactIndex[stateIndex] = -1
    else:
      compactIndex[stateIndex] = stateCount
      stateCount += 1
  var edgeCounts = newSeq[int32](stateCount * stateCount)
  for stateIndex in 0 .. transitionTable.len - 1:
    if wordEnds[stateIndex]:
      continue
    let rowIndex = compactIndex[stateIndex]
    for letterIndex in 0 .. alphabetSize - 1:
      let destination = compactIndex[transitionTable[stateIndex][letterIndex]]
      if destination >= 0:
        edgeCounts[rowIndex * stateCount + destination] += 1
  var edgeStart = newSeq[int](stateCount + 1)
  var edgeDestination = newSeq[int32](0)
  var edgeMultiplicity = newSeq[int32](0)
  for rowIndex in 0 .. stateCount - 1:
    for columnIndex in 0 .. stateCount - 1:
      let multiplicity = edgeCounts[rowIndex * stateCount + columnIndex]
      if multiplicity > 0:
        edgeDestination.add int32(columnIndex)
        edgeMultiplicity.add multiplicity
    edgeStart[rowIndex + 1] = edgeDestination.len
  let termCount = 2 * stateCount
  var sequence = newSeq[int](termCount)
  var counts = newSeq[int32](stateCount)
  var nextCounts = newSeq[int32](stateCount)
  counts[0] = 1
  sequence[0] = 1
  for step in 1 .. termCount - 1:
    for stateIndex in 0 .. stateCount - 1:
      nextCounts[stateIndex] = 0
    for stateIndex in 0 .. stateCount - 1:
      let count = counts[stateIndex]
      if count == 0:
        continue
      for edgeIndex in edgeStart[stateIndex] .. edgeStart[stateIndex + 1] - 1:
        nextCounts[edgeDestination[edgeIndex]] += count * edgeMultiplicity[edgeIndex]
    var total = 0
    for stateIndex in 0 .. stateCount - 1:
      nextCounts[stateIndex] = nextCounts[stateIndex] mod moduloBase32
      total += int(nextCounts[stateIndex])
    sequence[step] = total mod moduloBase
    for stateIndex in 0 .. stateCount - 1:
      counts[stateIndex] = nextCounts[stateIndex]
  result = (sequence, berlekampMassey(sequence))
  cache[key] = result

var modelCache = initTable[string, CachedModel]()

while hasDigits(inputData, scanPos):
  let wordCount = nextInt(inputData, scanPos)
  let articleLength = nextInt(inputData, scanPos)
  var words = newSeq[string](wordCount)
  for wordIndex in 0 .. wordCount - 1:
    words[wordIndex] = nextWord(inputData, scanPos)
  let key = sortedUnique(words).join("|")
  let model = buildModel(words, key, modelCache)
  let avoidingCount = linearTerm(model.sequence, model.recurrence, articleLength)
  let totalCount = powerModulo(alphabetSize, articleLength)
  appendOutput($((totalCount - avoidingCount + moduloBase) mod moduloBase))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0

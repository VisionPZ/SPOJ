{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const
  moveCount = 9
  combinationCount = 262144
  dialMask = 0x318c6318c63'i64
  moveTable = @[
    @[0, 1, 3, 4],
    @[0, 1, 2],
    @[1, 2, 4, 5],
    @[0, 3, 6],
    @[1, 3, 4, 5, 7],
    @[2, 5, 8],
    @[3, 4, 6, 7],
    @[6, 7, 8],
    @[4, 5, 7, 8]
  ]

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

var startingDials: array[9, int]
for clockIndex in 0..8:
  startingDials[clockIndex] = nextInt()

var moveDelta: array[moveCount, array[4, int64]]
for moveIndex in 0..<moveCount:
  var step: int64 = 0
  for clockIndex in moveTable[moveIndex]:
    step += 1'i64 shl (5 * clockIndex)
  for turns in 1..3:
    moveDelta[moveIndex][turns] = moveDelta[moveIndex][turns - 1] + step

var startValue: int64 = 0
for clockIndex in 0..8:
  startValue += int64(startingDials[clockIndex]) shl (5 * clockIndex)

var bestSequence: seq[int] = @[]
var haveBest = false

proc isBetter(candidate: seq[int]): bool =
  if not haveBest:
    return true
  if candidate.len != bestSequence.len:
    return candidate.len < bestSequence.len
  for index in 0..<candidate.len:
    if candidate[index] != bestSequence[index]:
      return candidate[index] < bestSequence[index]
  false

var counts: array[moveCount, int]
var deltaSum: int64 = 0
var totalTurns = 0
for _ in 0..<combinationCount:
  if (not haveBest or totalTurns <= bestSequence.len) and
     ((startValue + deltaSum) and dialMask) == 0:
    var sequence: seq[int] = @[]
    for moveIndex in 0..<moveCount:
      for _ in 0..<counts[moveIndex]:
        sequence.add(moveIndex + 1)
    if isBetter(sequence):
      bestSequence = sequence
      haveBest = true
  var position = 0
  while position < moveCount:
    if counts[position] < 3:
      deltaSum += moveDelta[position][1]
      inc counts[position]
      inc totalTurns
      break
    else:
      deltaSum -= moveDelta[position][3]
      counts[position] = 0
      totalTurns -= 3
      inc position

var outputBuffer = ""
for index in 0..<bestSequence.len:
  if index > 0:
    outputBuffer.add ' '
  outputBuffer.add $bestSequence[index]
outputBuffer.add '\n'
stdout.write outputBuffer

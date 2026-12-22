{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

var outputBuffer = ""

proc appendAnswer(value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc bestDisjoint(children: seq[int], groupStart, groupEnd, groupBest: seq[int]): int =
  if children.len == 0:
    return 0
  var ordered = newSeq[int](children.len)
  for i in 0..<children.len:
    ordered[i] = children[i]
  for i in 1..<ordered.len:
    let current = ordered[i]
    var j = i - 1
    while j >= 0 and groupEnd[ordered[j]] > groupEnd[current]:
      ordered[j + 1] = ordered[j]
      dec j
    ordered[j + 1] = current
  var prefixBest = newSeq[int](ordered.len + 1)
  for k in 0..<ordered.len:
    var previousValue = 0
    var p = k - 1
    while p >= 0:
      if groupEnd[ordered[p]] <= groupStart[ordered[k]]:
        previousValue = prefixBest[p + 1]
        break
      dec p
    let takeValue = groupBest[ordered[k]] + previousValue
    prefixBest[k + 1] = if takeValue > prefixBest[k]: takeValue else: prefixBest[k]
  prefixBest[ordered.len]

let caseCount = nextInt()
for _ in 0..<caseCount:
  let planeCount = nextInt()
  var arrival = newSeq[int](planeCount)
  var departure = newSeq[int](planeCount)
  for i in 0..<planeCount:
    arrival[i] = nextInt()
    departure[i] = nextInt()
  for i in 1..<planeCount:
    let currentArrival = arrival[i]
    let currentDeparture = departure[i]
    var j = i - 1
    while j >= 0 and (arrival[j] > currentArrival or (arrival[j] == currentArrival and departure[j] > currentDeparture)):
      arrival[j + 1] = arrival[j]
      departure[j + 1] = departure[j]
      dec j
    arrival[j + 1] = currentArrival
    departure[j + 1] = currentDeparture

  var groupStart = newSeq[int](planeCount)
  var groupEnd = newSeq[int](planeCount)
  var groupWeight = newSeq[int](planeCount)
  var groupCount = 0
  var index = 0
  while index < planeCount:
    var k = index
    while k < planeCount and arrival[k] == arrival[index] and departure[k] == departure[index]:
      inc k
    groupStart[groupCount] = arrival[index]
    groupEnd[groupCount] = departure[index]
    groupWeight[groupCount] = k - index
    inc groupCount
    index = k

  for i in 1..<groupCount:
    let currentStart = groupStart[i]
    let currentEnd = groupEnd[i]
    let currentLength = currentEnd - currentStart
    let currentWeight = groupWeight[i]
    var j = i - 1
    while j >= 0 and (groupEnd[j] - groupStart[j]) > currentLength:
      groupStart[j + 1] = groupStart[j]
      groupEnd[j + 1] = groupEnd[j]
      groupWeight[j + 1] = groupWeight[j]
      dec j
    groupStart[j + 1] = currentStart
    groupEnd[j + 1] = currentEnd
    groupWeight[j + 1] = currentWeight

  var groupBest = newSeq[int](groupCount)
  for i in 0..<groupCount:
    var children = newSeq[int](0)
    for j in 0..<groupCount:
      if j != i and groupStart[j] >= groupStart[i] and groupEnd[j] <= groupEnd[i]:
        children.add j
    groupBest[i] = groupWeight[i] + bestDisjoint(children, groupStart, groupEnd, groupBest)

  var allGroups = newSeq[int](groupCount)
  for i in 0..<groupCount:
    allGroups[i] = i
  appendAnswer(bestDisjoint(allGroups, groupStart, groupEnd, groupBest))

stdout.write outputBuffer
outputBuffer.setLen 0

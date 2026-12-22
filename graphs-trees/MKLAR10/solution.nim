{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const edgeBase = 1_000_000_001'i64
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

proc compareInt64(first: int64, second: int64): int =
  if first < second:
    -1
  elif first > second:
    1
  else:
    0

proc compareInt(first: int, second: int): int =
  if first < second:
    -1
  elif first > second:
    1
  else:
    0

var edgeKeys: seq[int64] = @[]
var distinctKids: seq[int] = @[]
var degree: seq[int] = @[]
var firstNeighbor: seq[int] = @[]
var secondNeighbor: seq[int] = @[]
var visited: seq[bool] = @[]
var pending: seq[int] = @[]

proc solveCase(kidCount: int, wishCount: int): bool =
  edgeKeys.setLen(wishCount)
  for wishIndex in 0..<wishCount:
    let firstKid = nextInt()
    let secondKid = nextInt()
    let lowKid = min(firstKid, secondKid)
    let highKid = max(firstKid, secondKid)
    edgeKeys[wishIndex] = int64(lowKid) * edgeBase + int64(highKid)
  sort(edgeKeys, compareInt64)
  var uniqueEdgeCount = 0
  var lastEdgeKey = int64(-1)
  for wishIndex in 0..<wishCount:
    let currentKey = edgeKeys[wishIndex]
    if uniqueEdgeCount == 0 or currentKey != lastEdgeKey:
      edgeKeys[uniqueEdgeCount] = currentKey
      inc uniqueEdgeCount
      lastEdgeKey = currentKey
  distinctKids.setLen(2 * uniqueEdgeCount)
  for edgeIndex in 0..<uniqueEdgeCount:
    distinctKids[2 * edgeIndex] = int(edgeKeys[edgeIndex] div edgeBase)
    distinctKids[2 * edgeIndex + 1] = int(edgeKeys[edgeIndex] mod edgeBase)
  sort(distinctKids, compareInt)
  var distinctCount = 0
  var lastKid = -1
  for position in 0..<distinctKids.len:
    let currentKid = distinctKids[position]
    if distinctCount == 0 or currentKid != lastKid:
      distinctKids[distinctCount] = currentKid
      inc distinctCount
      lastKid = currentKid
  distinctKids.setLen(distinctCount)
  degree.setLen(distinctCount)
  firstNeighbor.setLen(distinctCount)
  secondNeighbor.setLen(distinctCount)
  for kidIndex in 0..<distinctCount:
    degree[kidIndex] = 0
    firstNeighbor[kidIndex] = -1
    secondNeighbor[kidIndex] = -1
  for edgeIndex in 0..<uniqueEdgeCount:
    let lowIndex = binarySearch(distinctKids, int(edgeKeys[edgeIndex] div edgeBase))
    let highIndex = binarySearch(distinctKids, int(edgeKeys[edgeIndex] mod edgeBase))
    if degree[lowIndex] == 0:
      firstNeighbor[lowIndex] = highIndex
    elif degree[lowIndex] == 1:
      secondNeighbor[lowIndex] = highIndex
    inc degree[lowIndex]
    if degree[highIndex] == 0:
      firstNeighbor[highIndex] = lowIndex
    elif degree[highIndex] == 1:
      secondNeighbor[highIndex] = lowIndex
    inc degree[highIndex]
  for kidIndex in 0..<distinctCount:
    if degree[kidIndex] > 2:
      return false
  visited.setLen(distinctCount)
  for kidIndex in 0..<distinctCount:
    visited[kidIndex] = false
  var cycleCount = 0
  var cycleSize = 0
  for startKid in 0..<distinctCount:
    if visited[startKid]:
      continue
    pending.setLen(0)
    pending.add startKid
    visited[startKid] = true
    var componentSize = 0
    var hasDegreeOne = false
    while pending.len > 0:
      let currentKid = pending[pending.len - 1]
      pending.setLen(pending.len - 1)
      inc componentSize
      if degree[currentKid] == 1:
        hasDegreeOne = true
      let first = firstNeighbor[currentKid]
      if first != -1 and not visited[first]:
        visited[first] = true
        pending.add first
      let second = secondNeighbor[currentKid]
      if second != -1 and not visited[second]:
        visited[second] = true
        pending.add second
    if not hasDegreeOne:
      inc cycleCount
      cycleSize = componentSize
  if cycleCount == 0:
    return true
  cycleCount == 1 and cycleSize == kidCount

var outputBuffer = ""

proc appendOutput(character: char) =
  outputBuffer.add character
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while scanPos < inputData.len:
  let kidCount = nextInt()
  let wishCount = nextInt()
  if kidCount == 0:
    break
  if solveCase(kidCount, wishCount):
    appendOutput('Y')
  else:
    appendOutput('N')
  appendOutput('\n')

stdout.write outputBuffer
outputBuffer.setLen 0

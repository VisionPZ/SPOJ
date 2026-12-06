{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc digitCount(value: int): int =
  if value < 10:
    return 1
  if value < 100:
    return 2
  if value < 1000:
    return 3
  return 4

var isAllowed = newSeq[bool](0)
var rankOfChannel = newSeq[int](0)
var allowedChannel = newSeq[int](0)
var digitOfChannel = newSeq[int](0)
var nearestTyped = newSeq[int](0)
var digitNearest: array[5, seq[int]]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let channelCount = nextInt(inputData, scanPos)
  let bannedCount = nextInt(inputData, scanPos)
  isAllowed = newSeq[bool](channelCount + 1)
  for channelIndex in 1 .. channelCount:
    isAllowed[channelIndex] = true
  for bannedIndex in 0 .. bannedCount - 1:
    isAllowed[nextInt(inputData, scanPos)] = false
  let targetCount = nextInt(inputData, scanPos)
  var targets = newSeq[int](targetCount)
  for targetIndex in 0 .. targetCount - 1:
    targets[targetIndex] = nextInt(inputData, scanPos)
  rankOfChannel = newSeq[int](channelCount + 1)
  allowedChannel = newSeq[int](0)
  digitOfChannel = newSeq[int](0)
  for channelIndex in 1 .. channelCount:
    if isAllowed[channelIndex]:
      rankOfChannel[channelIndex] = allowedChannel.len
      allowedChannel.add channelIndex
      digitOfChannel.add digitCount(channelIndex)
  let allowedCount = allowedChannel.len
  for digitLength in 1 .. 4:
    digitNearest[digitLength] = newSeq[int](allowedCount)
    for position in 0 .. allowedCount - 1:
      digitNearest[digitLength][position] = allowedCount * 4
    var lastSeen = -1
    for step in 0 ..< 2 * allowedCount:
      let position = step mod allowedCount
      if digitOfChannel[position] == digitLength:
        lastSeen = step
      if lastSeen >= 0:
        let distance = step - lastSeen
        if distance < digitNearest[digitLength][position]:
          digitNearest[digitLength][position] = distance
    lastSeen = -1
    for step in 0 ..< 2 * allowedCount:
      let position = (2 * allowedCount - 1 - step) mod allowedCount
      if digitOfChannel[position] == digitLength:
        lastSeen = step
      if lastSeen >= 0:
        let distance = step - lastSeen
        if distance < digitNearest[digitLength][position]:
          digitNearest[digitLength][position] = distance
  nearestTyped = newSeq[int](allowedCount)
  for position in 0 .. allowedCount - 1:
    var bestTyped = digitOfChannel[position]
    for digitLength in 1 .. 4:
      let candidate = digitLength + digitNearest[digitLength][position]
      if candidate < bestTyped:
        bestTyped = candidate
    nearestTyped[position] = bestTyped
  let cycleDistance = allowedCount
  proc gapCost(firstChannel, secondChannel: int): int =
    if firstChannel == secondChannel:
      return 0
    let firstRank = rankOfChannel[firstChannel]
    let secondRank = rankOfChannel[secondChannel]
    var stepDistance = secondRank - firstRank
    if stepDistance < 0:
      stepDistance = -stepDistance
    if cycleDistance - stepDistance < stepDistance:
      stepDistance = cycleDistance - stepDistance
    var bestCost = digitCount(secondChannel)
    if stepDistance < bestCost:
      bestCost = stepDistance
    if nearestTyped[secondRank] < bestCost:
      bestCost = nearestTyped[secondRank]
    return bestCost
  var totalClicks = digitCount(targets[0])
  for targetIndex in 1 .. targetCount - 1:
    var gap = gapCost(targets[targetIndex - 1], targets[targetIndex])
    if targetIndex >= 2:
      let alternative = 1 + gapCost(targets[targetIndex - 2], targets[targetIndex])
      if alternative < gap:
        gap = alternative
    totalClicks = totalClicks + gap
  appendOutput("Case #" & $(caseIndex + 1) & ": " & $totalClicks)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

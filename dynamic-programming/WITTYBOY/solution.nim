{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infCost = 1000000000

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

proc relaxRing(values: var seq[int], ringSize: int) =
  for passIndex in 0 .. 1:
    var position = 0
    while position < ringSize:
      let nextPos = if position + 1 == ringSize: 0 else: position + 1
      let candidate = values[position] + 1
      if candidate < values[nextPos]:
        values[nextPos] = candidate
      position += 1
    position = ringSize - 1
    while position >= 0:
      let prevPos = if position == 0: ringSize - 1 else: position - 1
      let candidate = values[position] + 1
      if candidate < values[prevPos]:
        values[prevPos] = candidate
      position -= 1

var isAllowed = newSeq[bool](0)
var rankOfChannel = newSeq[int](0)
var digitOfChannel = newSeq[int](0)
var nearestTyped = newSeq[int](0)
var dp = newSeq[int](0)
var nextDp = newSeq[int](0)
var walkFromPrev = newSeq[int](0)

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let channelCount = nextInt(inputData, scanPos)
  let bannedCount = nextInt(inputData, scanPos)
  isAllowed.setLen(channelCount + 1)
  for channelIndex in 1 .. channelCount:
    isAllowed[channelIndex] = true
  for bannedIndex in 0 .. bannedCount - 1:
    isAllowed[nextInt(inputData, scanPos)] = false
  let targetCount = nextInt(inputData, scanPos)
  var targets = newSeq[int](targetCount)
  for targetIndex in 0 .. targetCount - 1:
    targets[targetIndex] = nextInt(inputData, scanPos)
  rankOfChannel.setLen(channelCount + 1)
  digitOfChannel.setLen(0)
  for channelIndex in 1 .. channelCount:
    if isAllowed[channelIndex]:
      rankOfChannel[channelIndex] = digitOfChannel.len
      digitOfChannel.add digitCount(channelIndex)
  let allowedCount = digitOfChannel.len
  nearestTyped.setLen(allowedCount)
  for position in 0 .. allowedCount - 1:
    nearestTyped[position] = digitOfChannel[position]
  if allowedCount > 1:
    relaxRing(nearestTyped, allowedCount)
  dp.setLen(allowedCount)
  nextDp.setLen(allowedCount)
  walkFromPrev.setLen(allowedCount)
  for position in 0 .. allowedCount - 1:
    dp[position] = infCost
  var dpNone = digitCount(targets[0])
  for targetIndex in 1 .. targetCount - 1:
    let fromRank = rankOfChannel[targets[targetIndex - 1]]
    let toRank = rankOfChannel[targets[targetIndex]]
    if fromRank == toRank:
      continue
    var bestPrev = dpNone
    for position in 0 .. allowedCount - 1:
      if dp[position] < bestPrev:
        bestPrev = dp[position]
      walkFromPrev[position] = dp[position] + 1
    if allowedCount > 1:
      relaxRing(walkFromPrev, allowedCount)
    for position in 0 .. allowedCount - 1:
      nextDp[position] = infCost
    let targetDigits = digitOfChannel[toRank]
    let leftTarget = if toRank == 0: allowedCount - 1 else: toRank - 1
    let rightTarget = if toRank + 1 == allowedCount: 0 else: toRank + 1
    for prevRank in 0 .. allowedCount - 1:
      var stepDistance = fromRank - prevRank
      if stepDistance < 0:
        stepDistance = -stepDistance
      if allowedCount - stepDistance < stepDistance:
        stepDistance = allowedCount - stepDistance
      let directDist = if stepDistance < nearestTyped[prevRank]: stepDistance else: nearestTyped[prevRank]
      var reachCost = bestPrev + directDist
      if walkFromPrev[prevRank] < reachCost:
        reachCost = walkFromPrev[prevRank]
      if prevRank != toRank:
        let typedCost = reachCost + targetDigits
        if typedCost < nextDp[prevRank]:
          nextDp[prevRank] = typedCost
      if prevRank == leftTarget or prevRank == rightTarget:
        let dialCost = reachCost + 1
        if dialCost < nextDp[prevRank]:
          nextDp[prevRank] = dialCost
    let directPrevCost = dp[toRank] + 1
    if directPrevCost < nextDp[fromRank]:
      nextDp[fromRank] = directPrevCost
    for position in 0 .. allowedCount - 1:
      dp[position] = nextDp[position]
    dpNone = infCost
  var totalClicks = dpNone
  for position in 0 .. allowedCount - 1:
    if dp[position] < totalClicks:
      totalClicks = dp[position]
  appendOutput("Case #" & $(caseIndex + 1) & ": " & $totalClicks)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

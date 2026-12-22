{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  unreachableHeight = -1'i64

type
  Ride = object
    minHeight: int64
    cost: int
    gain: int64

var
  outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendLine(text: string) =
  outputBuffer.add(text)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc readAllInput(): string =
  result = ""
  var line = ""
  while readLine(stdin, line):
    result.add(line)
    result.add(' ')

proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc(scanPos)
  var parsed: int64 = 0
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    parsed = parsed * 10 + int64(code - firstDigitValue)
    inc(scanPos)
  return parsed

proc sortRidesByHeight(rides: var seq[Ride]) =
  let rideCount = rides.len
  for index in 1 ..< rideCount:
    let currentRide = rides[index]
    var insertPos = index
    while insertPos > 0 and rides[insertPos - 1].minHeight > currentRide.minHeight:
      rides[insertPos] = rides[insertPos - 1]
      dec(insertPos)
    rides[insertPos] = currentRide

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let rideCount = int(nextInt(inputData, scanPos))
  let budget = int(nextInt(inputData, scanPos))
  let startHeight = nextInt(inputData, scanPos)

  var rides = newSeq[Ride](rideCount)
  var validCount = 0
  var maxRequiredHeight: int64 = 0
  for rideIdx in 0 ..< rideCount:
    let reqHeight = nextInt(inputData, scanPos)
    let rideCost = int(nextInt(inputData, scanPos))
    let heightGain = nextInt(inputData, scanPos)
    if rideCost <= budget:
      rides[validCount] = Ride(minHeight: reqHeight, cost: rideCost, gain: heightGain)
      inc(validCount)
      if reqHeight > maxRequiredHeight:
        maxRequiredHeight = reqHeight
  rides.setLen(validCount)

  sortRidesByHeight(rides)

  let stride = budget + 1
  var bestHeight = newSeq[int64]((validCount + 1) * stride)
  for idx in 0 ..< bestHeight.len:
    bestHeight[idx] = unreachableHeight

  var rowMaxHeight = newSeq[int64](validCount + 1)
  for idx in 0 ..< rowMaxHeight.len:
    rowMaxHeight[idx] = unreachableHeight

  var clampedStart = startHeight
  if clampedStart > maxRequiredHeight:
    clampedStart = maxRequiredHeight

  bestHeight[0] = clampedStart
  rowMaxHeight[0] = clampedStart
  var maxTaken = 0
  var maxReachableHeight = clampedStart

  for rideIdx in 0 ..< validCount:
    let currentRide = rides[rideIdx]
    if currentRide.minHeight > maxReachableHeight:
      break
    let rideCost = currentRide.cost
    let maxSpend = budget - rideCost
    let rideReq = currentRide.minHeight
    let rideGain = currentRide.gain
    var nextMaxTaken = maxTaken
    for count in countdown(maxTaken, 0):
      if rowMaxHeight[count] < rideReq:
        continue
      let srcOffset = count * stride
      let dstOffset = (count + 1) * stride + rideCost
      for spend in countdown(maxSpend, 0):
        let prevHeight = bestHeight[srcOffset + spend]
        if prevHeight < rideReq:
          continue
        var nextHeight = prevHeight + rideGain
        if nextHeight > maxRequiredHeight:
          nextHeight = maxRequiredHeight
        let targetIdx = dstOffset + spend
        if nextHeight > bestHeight[targetIdx]:
          bestHeight[targetIdx] = nextHeight
          if nextHeight > rowMaxHeight[count + 1]:
            rowMaxHeight[count + 1] = nextHeight
          if nextHeight > maxReachableHeight:
            maxReachableHeight = nextHeight
          if count + 1 > nextMaxTaken:
            nextMaxTaken = count + 1
    maxTaken = nextMaxTaken

  appendLine($maxTaken)
  flushOutput()

solve()

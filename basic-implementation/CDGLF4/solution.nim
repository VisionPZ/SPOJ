{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  initialInputCap = 1 shl 20
  firstDigitValue = 48
  lastDigitValue = 57
  minusChar = '-'

proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if (charCode >= firstDigitValue and charCode <= lastDigitValue) or
        inputData[scanPos] == minusChar:
      break
    inc scanPos
  if scanPos >= dataLength:
    return 0
  var isNegative = false
  if inputData[scanPos] == minusChar:
    isNegative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  if isNegative:
    return -value
  return value

proc solve() =
  var inputData = newStringOfCap(initialInputCap)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'

  var scanPos = 0
  let houseCount = int(nextInt(inputData, scanPos))
  if houseCount <= 0:
    return

  var runStart = newSeq[int32](houseCount + 1)
  var runEnd = newSeq[int32](houseCount + 1)
  var previousVote: int64 = 0
  var hasPrevious = false
  var currentStart: int32 = 1

  for houseIndex in 1 .. houseCount:
    let vote = nextInt(inputData, scanPos)
    if (not hasPrevious) or vote != previousVote:
      if hasPrevious:
        let previousEnd = int32(houseIndex - 1)
        var fillIndex = int(currentStart)
        while fillIndex < houseIndex:
          runEnd[fillIndex] = previousEnd
          inc fillIndex
      currentStart = int32(houseIndex)
      previousVote = vote
      hasPrevious = true
    runStart[houseIndex] = currentStart

  let finalEnd = int32(houseCount)
  var fillIndex = int(currentStart)
  while fillIndex <= houseCount:
    runEnd[fillIndex] = finalEnd
    inc fillIndex

  let queryCount = int(nextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)

  for queryIndex in 1 .. queryCount:
    let leftIndex = int(nextInt(inputData, scanPos))
    let rightIndex = int(nextInt(inputData, scanPos))
    let middleIndex = (leftIndex + rightIndex) shr 1
    var startInRange = int(runStart[middleIndex])
    if startInRange < leftIndex:
      startInRange = leftIndex
    var endInRange = int(runEnd[middleIndex])
    if endInRange > rightIndex:
      endInRange = rightIndex
    let runLength = endInRange - startInRange + 1
    let halfLength = (rightIndex - leftIndex + 1) shr 1
    if runLength > halfLength:
      outputBuffer.add "yes\n"
    else:
      outputBuffer.add "no\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()

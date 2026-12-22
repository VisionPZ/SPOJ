{.push checks: off.}
{.passC: "-O3".}

const
  modValue: int64 = 1000000007'i64
  maxNodes = 10000
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let digitCode = int(inputData[scanPos])
    if digitCode >= firstDigitValue and digitCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < dataLength:
    let digitCode = int(inputData[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + (digitCode - firstDigitValue)
    inc scanPos
  result = value

proc main() =
  var factorials = newSeq[int64](maxNodes + 1)
  factorials[0] = 1'i64
  for nodeIdx in 1..maxNodes:
    factorials[nodeIdx] = (factorials[nodeIdx - 1] * int64(nodeIdx)) mod modValue

  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add(' ')

  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)

  var degrees = newSeq[int32](maxNodes)
  var leafCounts = newSeq[int32](maxNodes)
  var internalDegrees = newSeq[int32](maxNodes)
  var edgeStart = newSeq[int32](maxNodes)
  var edgeEnd = newSeq[int32](maxNodes)
  var outputBuffer = ""

  for caseIdx in 0..<caseCount:
    let cityCount = nextInt(inputData, scanPos)
    let edgeCount = cityCount - 1
    for nodeIdx in 0..<cityCount:
      degrees[nodeIdx] = 0
      leafCounts[nodeIdx] = 0
      internalDegrees[nodeIdx] = 0

    for edgeIdx in 0..<edgeCount:
      let firstCity = nextInt(inputData, scanPos)
      let secondCity = nextInt(inputData, scanPos)
      edgeStart[edgeIdx] = int32(firstCity)
      edgeEnd[edgeIdx] = int32(secondCity)
      inc degrees[firstCity]
      inc degrees[secondCity]

    for edgeIdx in 0..<edgeCount:
      let firstCity = int(edgeStart[edgeIdx])
      let secondCity = int(edgeEnd[edgeIdx])
      if degrees[firstCity] >= 2:
        if degrees[secondCity] >= 2:
          inc internalDegrees[firstCity]
        else:
          inc leafCounts[firstCity]
      if degrees[secondCity] >= 2:
        if degrees[firstCity] >= 2:
          inc internalDegrees[secondCity]
        else:
          inc leafCounts[secondCity]

    var internalCount = 0
    for nodeIdx in 0..<cityCount:
      if degrees[nodeIdx] >= 2:
        inc internalCount

    var answer: int64 = 0
    if internalCount <= 1:
      answer = factorials[cityCount - 1]
    else:
      var ways: int64 = 2
      for nodeIdx in 0..<cityCount:
        if degrees[nodeIdx] >= 2:
          if internalDegrees[nodeIdx] > 2:
            ways = 0
            break
          ways = (ways * factorials[int(leafCounts[nodeIdx])]) mod modValue
      answer = ways

    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()

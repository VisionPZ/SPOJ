{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const
  maxCities = 200
  matrixStride = maxCities + 1
  readChunkSize = 1 shl 18
  outputFlushLimit = 1 shl 18
  absentEdgeCost: int64 = 1_000_000_000'i64
  slackSentinel: int64 = 1_000_000_000_000_000'i64

var
  inputData = ""
  readChunk = newString(readChunkSize)
  scanPos = 0
  outputBuffer = ""
  costMatrix: array[matrixStride * matrixStride, int64]
  outDegree: array[matrixStride, int]
  inDegree: array[matrixStride, int]
  potRow: array[matrixStride, int64]
  potCol: array[matrixStride, int64]
  minSlack: array[matrixStride, int64]
  matchRow: array[matrixStride, int]
  prevColumn: array[matrixStride, int]
  visitedCol: array[matrixStride, bool]

proc readAllStdin() =
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkSize)
    if bytesRead <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + bytesRead)
    copyMem(addr inputData[oldLen], addr readChunk[0], bytesRead)

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(text: string) =
  if outputBuffer.len > outputFlushLimit - 32:
    flushOutput()
  outputBuffer.add text
  outputBuffer.add '\n'

proc appendIntLine(value: int64) =
  if outputBuffer.len > outputFlushLimit - 32:
    flushOutput()
  var digits: array[32, char]
  var count = 0
  var number = value
  if number == 0:
    digits[count] = '0'
    inc count
  else:
    while number > 0:
      digits[count] = char(ord('0') + int(number mod 10))
      number = number div 10
      inc count
  var i = count - 1
  while i >= 0:
    outputBuffer.add digits[i]
    dec i
  outputBuffer.add '\n'

proc solveMinCycleCover(cityCount: int): int64 =
  if cityCount == 0:
    return 0
  if cityCount == 1:
    return absentEdgeCost
  for i in 1..cityCount:
    if outDegree[i] == 0 or inDegree[i] == 0:
      return absentEdgeCost
  for i in 0..cityCount:
    potRow[i] = 0
    potCol[i] = 0
    matchRow[i] = 0
    prevColumn[i] = 0
  for startRow in 1..cityCount:
    matchRow[0] = startRow
    var currentCol = 0
    for j in 0..cityCount:
      minSlack[j] = slackSentinel
      visitedCol[j] = false
    while true:
      visitedCol[currentCol] = true
      let activeRow = matchRow[currentCol]
      let rowBase = activeRow * matrixStride
      var minDelta = slackSentinel
      var nextCol = 0
      for j in 1..cityCount:
        if not visitedCol[j]:
          let slack = costMatrix[rowBase + j] - potRow[activeRow] - potCol[j]
          if slack < minSlack[j]:
            minSlack[j] = slack
            prevColumn[j] = currentCol
          if minSlack[j] < minDelta:
            minDelta = minSlack[j]
            nextCol = j
      for j in 0..cityCount:
        if visitedCol[j]:
          potRow[matchRow[j]] += minDelta
          potCol[j] -= minDelta
        else:
          minSlack[j] -= minDelta
      currentCol = nextCol
      if matchRow[currentCol] == 0:
        break
    while true:
      let previousCol = prevColumn[currentCol]
      matchRow[currentCol] = matchRow[previousCol]
      currentCol = previousCol
      if currentCol == 0:
        break
  var totalDistance: int64 = 0
  for j in 1..cityCount:
    let matchedRow = matchRow[j]
    let edgeCost = costMatrix[matchedRow * matrixStride + j]
    if edgeCost >= absentEdgeCost:
      return absentEdgeCost
    totalDistance += edgeCost
  totalDistance

proc run() =
  readAllStdin()
  let caseCount = nextInt()
  for caseIndex in 0..<caseCount:
    let cityCount = nextInt()
    let roadCount = nextInt()
    for i in 1..cityCount:
      outDegree[i] = 0
      inDegree[i] = 0
      let rowBase = i * matrixStride
      for j in 1..cityCount:
        costMatrix[rowBase + j] = absentEdgeCost
    for roadIndex in 0..<roadCount:
      let fromCity = nextInt()
      let toCity = nextInt()
      let distance = int64(nextInt())
      let cellIndex = fromCity * matrixStride + toCity
      if costMatrix[cellIndex] == absentEdgeCost:
        inc outDegree[fromCity]
        inc inDegree[toCity]
      if distance < costMatrix[cellIndex]:
        costMatrix[cellIndex] = distance
    let answer = solveMinCycleCover(cityCount)
    if answer >= absentEdgeCost:
      appendLine("Impossible")
    else:
      appendIntLine(answer)
  flushOutput()

run()

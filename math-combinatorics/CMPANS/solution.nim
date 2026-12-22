{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  maxMatrixSize = 700
  firstDigitValue = 48
  vectorMask = 0x3FFFFFFF'u64
  hashMultiplier = 1315423911'u64
  caseMixer = 0xD6E8FEB86659FD93'u64
  seedOffset = 0x243F6A8885A308D3'u64
  goldenGamma = 0x9E3779B97F4A7C15'u64
  mixPrimeOne = 0xBF58476D1CE4E5B9'u64
  mixPrimeTwo = 0x94D049BB133111EB'u64

var
  inputData = newString(readChunkBytes)
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes)
  adjMatrix: array[maxMatrixSize * maxMatrixSize, uint8]
  firstVec: array[maxMatrixSize, int64]
  secondVec: array[maxMatrixSize, int64]
  firstProdOne: array[maxMatrixSize, int64]
  firstProdTwo: array[maxMatrixSize, int64]
  secondProdOne: array[maxMatrixSize, int64]
  secondProdTwo: array[maxMatrixSize, int64]
  prngState = goldenGamma

proc nextRand(): uint64 =
  prngState += goldenGamma
  var mixed = prngState
  mixed = (mixed xor (mixed shr 30)) * mixPrimeOne
  mixed = (mixed xor (mixed shr 27)) * mixPrimeTwo
  result = mixed xor (mixed shr 31)

proc loadAllInput() =
  inputLength = 0
  while true:
    if inputLength == inputData.len:
      inputData.setLen(inputData.len shl 1)
    let readBytes = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
    if readBytes <= 0:
      break
    inputLength += readBytes
  inputData.setLen(inputLength)

proc nextInt(hasValue: var bool): int =
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  if scanPos >= inputLength:
    hasValue = false
    return 0
  var parsed = 0
  while scanPos < inputLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    parsed = parsed * 10 + digit
    inc(scanPos)
  hasValue = true
  return parsed

proc skipInt() =
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  while scanPos < inputLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    inc(scanPos)

proc writeAnswer(text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solve() =
  loadAllInput()
  var hasValue = true
  var caseIndex = 0
  while true:
    let cityCount = nextInt(hasValue)
    if not hasValue or cityCount == 0:
      break
    inc(caseIndex)
    var matrixHash = uint64(cityCount) xor (uint64(caseIndex) * caseMixer)
    for row in 0 ..< cityCount:
      let rowOffset = row * cityCount
      for col in 0 ..< cityCount:
        let edgeCount = nextInt(hasValue)
        adjMatrix[rowOffset + col] = uint8(edgeCount)
        matrixHash = matrixHash * hashMultiplier + uint64(edgeCount + 1)

    prngState = matrixHash xor seedOffset
    for col in 0 ..< cityCount:
      firstVec[col] = int64(nextRand() and vectorMask) + 1'i64
      secondVec[col] = int64(nextRand() and vectorMask) + 1'i64

    for row in 0 ..< cityCount:
      let rowOffset = row * cityCount
      var sumOne = 0'i64
      var sumTwo = 0'i64
      for col in 0 ..< cityCount:
        let edgeCount = int64(adjMatrix[rowOffset + col])
        sumOne += edgeCount * firstVec[col]
        sumTwo += edgeCount * secondVec[col]
      firstProdOne[row] = sumOne
      firstProdTwo[row] = sumTwo

    for row in 0 ..< cityCount:
      let rowOffset = row * cityCount
      var sumOne = 0'i64
      var sumTwo = 0'i64
      for col in 0 ..< cityCount:
        let edgeCount = int64(adjMatrix[rowOffset + col])
        sumOne += edgeCount * firstProdOne[col]
        sumTwo += edgeCount * firstProdTwo[col]
      secondProdOne[row] = sumOne
      secondProdTwo[row] = sumTwo

    var isMatch = true
    for row in 0 ..< cityCount:
      if isMatch:
        var friendSumOne = 0'i64
        var friendSumTwo = 0'i64
        for col in 0 ..< cityCount:
          let friendValue = int64(nextInt(hasValue))
          friendSumOne += friendValue * firstVec[col]
          friendSumTwo += friendValue * secondVec[col]
        if friendSumOne != secondProdOne[row] or friendSumTwo != secondProdTwo[row]:
          isMatch = false
      else:
        for col in 0 ..< cityCount:
          skipInt()

    if isMatch:
      writeAnswer("YES\n")
    else:
      writeAnswer("NO\n")

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()

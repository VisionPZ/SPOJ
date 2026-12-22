{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxDatasetBytes = 5000
  maxEncodedBytes = 5100
  minRunLength = 3
  maxRunLength = 130
  maxLiteralLength = 128
  bytesPerLine = 40
  runFlag = 128
  asciiZero = 48
  asciiNine = 57
  hexDigits = "0123456789ABCDEF"

proc buildHexTable(): array[256, int] =
  for idx in 0 .. 255:
    result[idx] = -1
  for idx in 0 .. 9:
    result[ord('0') + idx] = idx
  for idx in 0 .. 5:
    result[ord('A') + idx] = 10 + idx
    result[ord('a') + idx] = 10 + idx

proc readAllInput(): string =
  var inputData = newString(readChunkBytes)
  var inputLength = 0
  while true:
    if inputLength + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = readBuffer(stdin, addr inputData[inputLength], readChunkBytes)
    if bytesRead == 0:
      break
    inputLength += bytesRead
  inputData.setLen(inputLength)
  return inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code >= asciiZero and code <= asciiNine:
      break
    inc scanPos
  var value = 0
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code < asciiZero or code > asciiNine:
      break
    value = value * 10 + (code - asciiZero)
    inc scanPos
  return value

proc nextHexByte(inputData: string, scanPos: var int, hexTable: array[256, int]): int =
  let inputLength = inputData.len
  var highNibble = -1
  while scanPos < inputLength:
    let val = hexTable[ord(inputData[scanPos])]
    inc scanPos
    if val >= 0:
      highNibble = val
      break
  var lowNibble = -1
  while scanPos < inputLength:
    let val = hexTable[ord(inputData[scanPos])]
    inc scanPos
    if val >= 0:
      lowNibble = val
      break
  return (highNibble shl 4) or lowNibble

proc flushLiterals(literalBytes: var array[maxLiteralLength, int],
                   literalCount: var int,
                   encodedBytes: var array[maxEncodedBytes, int],
                   encodedLength: var int) =
  if literalCount == 0:
    return
  encodedBytes[encodedLength] = literalCount - 1
  inc encodedLength
  for idx in 0 ..< literalCount:
    encodedBytes[encodedLength] = literalBytes[idx]
    inc encodedLength
  literalCount = 0

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  let hexTable = buildHexTable()
  let inputData = readAllInput()
  var scanPos = 0
  let datasetCount = nextInt(inputData, scanPos)
  var rawBytes: array[maxDatasetBytes, int]
  var literalBytes: array[maxLiteralLength, int]
  var encodedBytes: array[maxEncodedBytes, int]
  var outputBuffer = newStringOfCap(flushBlockBytes + 16384)
  for datasetIdx in 0 ..< datasetCount:
    let datasetNumber = nextInt(inputData, scanPos)
    let byteCount = nextInt(inputData, scanPos)
    for idx in 0 ..< byteCount:
      rawBytes[idx] = nextHexByte(inputData, scanPos, hexTable)
    var bytePos = 0
    var literalCount = 0
    var encodedLength = 0
    while bytePos < byteCount:
      let currentByte = rawBytes[bytePos]
      if bytePos + 2 < byteCount and
         rawBytes[bytePos + 1] == currentByte and
         rawBytes[bytePos + 2] == currentByte:
        flushLiterals(literalBytes, literalCount, encodedBytes, encodedLength)
        var runLength = minRunLength
        while bytePos + runLength < byteCount and
              runLength < maxRunLength and
              rawBytes[bytePos + runLength] == currentByte:
          inc runLength
        encodedBytes[encodedLength] = runFlag or (runLength - minRunLength)
        inc encodedLength
        encodedBytes[encodedLength] = currentByte
        inc encodedLength
        bytePos += runLength
      else:
        literalBytes[literalCount] = currentByte
        inc literalCount
        inc bytePos
        if literalCount == maxLiteralLength:
          flushLiterals(literalBytes, literalCount, encodedBytes, encodedLength)
    flushLiterals(literalBytes, literalCount, encodedBytes, encodedLength)
    outputBuffer.add($datasetNumber)
    outputBuffer.add(' ')
    outputBuffer.add($encodedLength)
    outputBuffer.add('\n')
    var lineByteCount = 0
    for idx in 0 ..< encodedLength:
      let encodedVal = encodedBytes[idx]
      outputBuffer.add(hexDigits[encodedVal shr 4])
      outputBuffer.add(hexDigits[encodedVal and 15])
      inc lineByteCount
      if lineByteCount == bytesPerLine:
        outputBuffer.add('\n')
        lineByteCount = 0
    if lineByteCount > 0:
      outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
  flushOutput(outputBuffer)

main()

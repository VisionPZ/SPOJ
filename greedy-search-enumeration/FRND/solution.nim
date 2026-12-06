{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const nameBits = 20
const readChunkBytes = 1 shl 20

var inputData = ""
var readChunk = newString(readChunkBytes)
while true:
  let gotBytes = readBuffer(stdin, addr readChunk[0], readChunkBytes)
  if gotBytes <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen oldLen + gotBytes
  copyMem(addr inputData[oldLen], addr readChunk[0], gotBytes)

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

let residentCount = nextInt(inputData, scanPos)
if residentCount == 1:
  appendOutput($(nextInt(inputData, scanPos)))
  outputBuffer.add '\n'
else:
  var setBitCounts: array[nameBits, int64]
  var residentIndex = 0
  while residentIndex < residentCount:
    let nameValue = nextInt(inputData, scanPos)
    setBitCounts[0] += int64(nameValue and 1)
    setBitCounts[1] += int64((nameValue shr 1) and 1)
    setBitCounts[2] += int64((nameValue shr 2) and 1)
    setBitCounts[3] += int64((nameValue shr 3) and 1)
    setBitCounts[4] += int64((nameValue shr 4) and 1)
    setBitCounts[5] += int64((nameValue shr 5) and 1)
    setBitCounts[6] += int64((nameValue shr 6) and 1)
    setBitCounts[7] += int64((nameValue shr 7) and 1)
    setBitCounts[8] += int64((nameValue shr 8) and 1)
    setBitCounts[9] += int64((nameValue shr 9) and 1)
    setBitCounts[10] += int64((nameValue shr 10) and 1)
    setBitCounts[11] += int64((nameValue shr 11) and 1)
    setBitCounts[12] += int64((nameValue shr 12) and 1)
    setBitCounts[13] += int64((nameValue shr 13) and 1)
    setBitCounts[14] += int64((nameValue shr 14) and 1)
    setBitCounts[15] += int64((nameValue shr 15) and 1)
    setBitCounts[16] += int64((nameValue shr 16) and 1)
    setBitCounts[17] += int64((nameValue shr 17) and 1)
    setBitCounts[18] += int64((nameValue shr 18) and 1)
    setBitCounts[19] += int64((nameValue shr 19) and 1)
    residentIndex += 1
  var planetValue: int64 = 0
  var bitIndex = 0
  while bitIndex < nameBits:
    let onesCount = setBitCounts[bitIndex]
    planetValue += onesCount * (int64(residentCount) - onesCount) * (int64(1) shl bitIndex)
    bitIndex += 1
  appendOutput($planetValue)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0

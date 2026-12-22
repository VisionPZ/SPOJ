{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const readBlockBytes = 1 shl 16

var inputData = ""
var readBlock = newString(readBlockBytes)

while true:
  let readBytes = stdin.readBuffer(addr readBlock[0], readBlockBytes)
  if readBytes <= 0:
    break
  let previousLength = inputData.len
  inputData.setLen(previousLength + readBytes)
  copyMem(addr inputData[previousLength], addr readBlock[0], readBytes)

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  sign * value

let houseCount = nextInt()
var milkBalance = 0'i64
var totalWork = 0'i64

for _ in 0..<houseCount:
  milkBalance += nextInt()
  if milkBalance < 0:
    totalWork -= milkBalance
  else:
    totalWork += milkBalance

stdout.write $totalWork & "\n"

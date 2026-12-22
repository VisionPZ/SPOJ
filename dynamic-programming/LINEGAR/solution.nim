{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  initialInputBytes = 1 shl 16
  firstDigitValue = 48
  maxBalanceSpan = 2

var
  inputData = newString(initialInputBytes)
  inputLength = 0
  scanPos = 0
  outputBuffer = newString(0)

proc readAllInput() =
  while true:
    if inputLength == inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[inputLength], inputData.len - inputLength)
    if bytesRead <= 0:
      break
    inputLength += bytesRead

proc readNextInt(): int =
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= firstDigitValue + 9:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > firstDigitValue + 9:
      break
    parsedValue = parsedValue * 10 + (byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue

proc readNextPlant(): char =
  while scanPos < inputLength:
    let plantChar = inputData[scanPos]
    inc scanPos
    if plantChar == 'L' or plantChar == 'P':
      return plantChar
  result = 'L'

proc appendLine(value: int) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc computeGardenRank() =
  readAllInput()
  let plantCount = readNextInt()
  let modulus = readNextInt()
  let halfLimit = (plantCount + 1) div 2
  var powTwo = newSeq[int32](halfLimit + 1)
  powTwo[0] = 1
  for stepIndex in 1..halfLimit:
    var doubled = int(powTwo[stepIndex - 1]) + int(powTwo[stepIndex - 1])
    if doubled >= modulus:
      doubled -= modulus
    powTwo[stepIndex] = int32(doubled)
  var minBalance = 0
  var maxBalance = 0
  var curBalance = 0
  var gardenRank = 1
  for plantIndex in 0..<plantCount:
    let plantChar = readNextPlant()
    if plantChar == 'P':
      let tryBalance = curBalance + 1
      let tryMax = if tryBalance > maxBalance: tryBalance else: maxBalance
      let trySpan = tryMax - minBalance
      if trySpan <= maxBalanceSpan:
        let remaining = plantCount - 1 - plantIndex
        let halfUp = (remaining + 1) div 2
        let halfDown = remaining div 2
        var addCount = 0
        if trySpan == 1:
          addCount = int(powTwo[halfUp]) + int(powTwo[halfDown]) - 1
          if addCount < 0:
            addCount += modulus
          elif addCount >= modulus:
            addCount -= modulus
        else:
          if tryBalance - minBalance == 1:
            addCount = int(powTwo[halfUp])
          else:
            addCount = int(powTwo[halfDown])
        gardenRank += addCount
        if gardenRank >= modulus:
          gardenRank -= modulus
      dec curBalance
      if curBalance < minBalance:
        minBalance = curBalance
    else:
      inc curBalance
      if curBalance > maxBalance:
        maxBalance = curBalance
  appendLine(gardenRank)
  flushOutput()

computeGardenRank()

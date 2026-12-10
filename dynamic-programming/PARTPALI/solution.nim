{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add "\n"

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc countPalindromes(divisor, digitCount: int): int64 =
  if digitCount == 0: return 0
  let halfLength = (digitCount + 1) div 2
  var powerOfTen = newSeq[int](digitCount)
  powerOfTen[0] = 1 mod divisor
  for index in 1 ..< digitCount:
    powerOfTen[index] = powerOfTen[index - 1] * 10 mod divisor
  var digitWeight = newSeq[int](halfLength)
  for index in 0 ..< halfLength:
    digitWeight[index] = (powerOfTen[digitCount - 1 - index] + powerOfTen[index]) mod divisor
  if digitCount mod 2 == 1:
    digitWeight[halfLength - 1] = powerOfTen[halfLength - 1]
  var reachable = newSeq[int64](divisor)
  reachable[0] = 1
  for index in 0 ..< halfLength:
    var following = newSeq[int64](divisor)
    let smallestDigit = if index == 0: 1 else: 0
    for remainder in 0 ..< divisor:
      let ways = reachable[remainder]
      if ways == 0: continue
      for digit in smallestDigit .. 9:
        let nextRemainder = (remainder + digit * digitWeight[index]) mod divisor
        following[nextRemainder] += ways
    reachable = following
  return reachable[0]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let divisor = nextInt(inputData, scanPos)
  let digitCount = nextInt(inputData, scanPos)
  appendOutput($(countPalindromes(divisor, digitCount)))
  outputBuffer.add "\n"

stdout.write outputBuffer

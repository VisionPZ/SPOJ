{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

proc nextInt(buffer: string, scanPos: var int): int64 =
  let dataLength = buffer.len
  while scanPos < dataLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + int64(int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc isPrime(number: int64): bool =
  if number < 2:
    return false
  if number == 2 or number == 3:
    return true
  if (number mod 2) == 0 or (number mod 3) == 0:
    return false
  var divisor: int64 = 5
  while divisor <= number div divisor:
    if (number mod divisor) == 0 or (number mod (divisor + 2)) == 0:
      return false
    divisor += 6
  return true

var outputBuffer = ""

proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var knownLegs: seq[int64] = @[]
var knownCounts: seq[int64] = @[]

for caseNumber in 1'i64 .. caseCount:
  let speciesCount = nextInt(inputData, scanPos)
  let whistleCount = nextInt(inputData, scanPos)
  var previousLegs = nextInt(inputData, scanPos)
  var previousDrop: int64 = 0
  var validInput = previousLegs >= 0
  knownLegs.setLen 0
  knownCounts.setLen 0

  for step in 1'i64 .. whistleCount:
    let currentLegs = nextInt(inputData, scanPos)
    let currentDrop = previousLegs - currentLegs
    if currentLegs < 0 or currentDrop < 0:
      validInput = false
    if step >= 2:
      let exactCount = previousDrop - currentDrop
      if exactCount < 0:
        validInput = false
      elif validInput and exactCount > 0:
        knownLegs.add(step - 1)
        knownCounts.add(exactCount)
    previousLegs = currentLegs
    previousDrop = currentDrop

  let remainingAnimals = previousDrop
  let remainingLegs = previousLegs
  let remainingKinds = speciesCount - int64(knownLegs.len)
  var status = 0

  if validInput and remainingKinds >= 0 and remainingAnimals >= 0 and remainingLegs >= 0:
    if remainingKinds == 0:
      if remainingAnimals == 0 and remainingLegs == 0:
        status = 1
    elif remainingKinds == 1:
      if remainingAnimals >= 1 and (remainingLegs mod remainingAnimals) == 0:
        knownLegs.add(whistleCount + (remainingLegs div remainingAnimals))
        knownCounts.add(remainingAnimals)
        status = 1
    elif remainingKinds == 2:
      if remainingAnimals >= 2 and remainingLegs >= 1:
        if remainingLegs == 1:
          knownLegs.add(whistleCount)
          knownCounts.add(remainingAnimals - 1)
          knownLegs.add(whistleCount + 1)
          knownCounts.add(1)
          status = 1
        elif remainingLegs == remainingAnimals and isPrime(remainingAnimals):
          knownLegs.add(whistleCount)
          knownCounts.add(remainingAnimals - 1)
          knownLegs.add(whistleCount + remainingAnimals)
          knownCounts.add(1)
          status = 1
        else:
          status = 2
    else:
      let minimumLegs = remainingKinds * (remainingKinds - 1) div 2
      if remainingAnimals >= remainingKinds and remainingLegs >= minimumLegs:
        if remainingLegs == minimumLegs:
          knownLegs.add(whistleCount)
          knownCounts.add(remainingAnimals - remainingKinds + 1)
          for offset in 1'i64 ..< remainingKinds:
            knownLegs.add(whistleCount + offset)
            knownCounts.add(1)
          status = 1
        elif remainingLegs == minimumLegs + 1 and remainingAnimals == remainingKinds:
          for offset in 0'i64 .. (remainingKinds - 2):
            knownLegs.add(whistleCount + offset)
            knownCounts.add(1)
          knownLegs.add(whistleCount + remainingKinds)
          knownCounts.add(1)
          status = 1
        else:
          status = 2

  outputBuffer.add "Case #"
  outputBuffer.add $caseNumber
  outputBuffer.add ":\n"
  if status == 0:
    outputBuffer.add "No Solution\n"
  elif status == 2:
    outputBuffer.add "Multiple Solutions\n"
  else:
    outputBuffer.add "Unique Solution\n"
    for idx in 0 ..< knownLegs.len:
      outputBuffer.add $knownLegs[idx]
      outputBuffer.add ' '
      outputBuffer.add $knownCounts[idx]
      outputBuffer.add '\n'
  flushIfFull()

if outputBuffer.len > 0:
  stdout.write outputBuffer

{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc nextToken(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos += 1
  return inputData[tokenStart ..< scanPos]

proc parseSmallInt(token: string): int =
  var value = 0
  for charPos in 0 .. token.len - 1:
    value = value * 10 + int(token[charPos]) - firstDigitValue
  return value

proc appendNumber(outputBuffer: var string, value: int) =
  if value >= 100:
    outputBuffer.add char(firstDigitValue + value div 100)
    outputBuffer.add char(firstDigitValue + (value div 10) mod 10)
  elif value >= 10:
    outputBuffer.add char(firstDigitValue + value div 10)
  outputBuffer.add char(firstDigitValue + value mod 10)

proc factoradicDigits(indexToken: string, elementCount: int): seq[int] =
  var remainder: seq[int]
  for charPos in countdown(indexToken.len - 1, 0):
    remainder.add int(indexToken[charPos]) - firstDigitValue
  var digits = newSeq[int](elementCount + 1)
  for divisor in 2 .. elementCount:
    var carry = 0
    for digitPos in countdown(remainder.len - 1, 0):
      var current = carry * 10 + remainder[digitPos]
      remainder[digitPos] = current div divisor
      carry = current mod divisor
    digits[divisor] = carry
  return digits

proc unrank(digits: seq[int], elementCount: int): seq[int] =
  var available: seq[int]
  for value in 1 .. elementCount:
    available.add value
  var permutation = newSeq[int](elementCount)
  for position in 0 .. elementCount - 1:
    let rank = digits[elementCount - position]
    permutation[position] = available[rank]
    available.delete(rank)
  return permutation

proc nextPermutation(permutation: var seq[int]): bool =
  var leftPos = permutation.len - 2
  while leftPos >= 0 and permutation[leftPos] >= permutation[leftPos + 1]:
    leftPos -= 1
  if leftPos < 0:
    return false
  var rightPos = permutation.len - 1
  while permutation[rightPos] <= permutation[leftPos]:
    rightPos -= 1
  swap permutation[leftPos], permutation[rightPos]
  var lowPos = leftPos + 1
  var highPos = permutation.len - 1
  while lowPos < highPos:
    swap permutation[lowPos], permutation[highPos]
    lowPos += 1
    highPos -= 1
  return true

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
let caseCount = parseSmallInt(nextToken(inputData, scanPos))
for _ in 1 .. caseCount:
  let elementCount = parseSmallInt(nextToken(inputData, scanPos))
  let indexToken = nextToken(inputData, scanPos)
  let permutationCount = parseSmallInt(nextToken(inputData, scanPos))
  let digits = factoradicDigits(indexToken, elementCount)
  var permutation = unrank(digits, elementCount)
  for emitted in 0 .. permutationCount - 1:
    for position in 0 .. elementCount - 1:
      appendNumber(outputBuffer, permutation[position])
      if position < elementCount - 1:
        outputBuffer.add ' '
    outputBuffer.add '\n'
    if not nextPermutation(permutation):
      permutation.setLen 0
      for value in 1 .. elementCount:
        permutation.add value
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer

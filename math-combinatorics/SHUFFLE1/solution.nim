{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const maxCards = 520
const firstDigitValue = 48
const answerLimit = 2147483647

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc gcdValue(left, right: int): int =
  var first = left
  var second = right
  while second != 0:
    let remainder = first mod second
    first = second
    second = remainder
  first

proc modInverse(value, modulus: int): int =
  var oldRemainder = value
  var remainder = modulus
  var oldCoefficient = 1
  var coefficient = 0
  while remainder != 0:
    let quotient = oldRemainder div remainder
    let nextRemainder = oldRemainder - quotient * remainder
    oldRemainder = remainder
    remainder = nextRemainder
    let nextCoefficient = oldCoefficient - quotient * coefficient
    oldCoefficient = coefficient
    coefficient = nextCoefficient
  ((oldCoefficient mod modulus) + modulus) mod modulus

var shufflePerm: array[maxCards + 1, int]
var wantedPerm: array[maxCards + 1, int]
var visitStamp: array[maxCards + 1, int]
var cycleNodes: array[maxCards, int]
var generation = 0
var outputBuffer = ""

while scanPos < inputData.len:
  let cardCount = nextInt()
  if cardCount == 0:
    break
  for card in 1..cardCount:
    shufflePerm[card] = nextInt()
  for card in 1..cardCount:
    wantedPerm[card] = nextInt()
  inc generation
  var modulusValue = 1
  var residueValue = 0
  var saturated = false
  var impossible = false
  for start in 1..cardCount:
    if visitStamp[start] == generation:
      continue
    var cycleLength = 0
    var node = start
    while visitStamp[node] != generation:
      visitStamp[node] = generation
      cycleNodes[cycleLength] = node
      inc cycleLength
      node = shufflePerm[node]
    let firstTarget = wantedPerm[cycleNodes[0]]
    var rotation = -1
    for offset in 0..<cycleLength:
      if cycleNodes[offset] == firstTarget:
        rotation = offset
        break
    if rotation < 0:
      impossible = true
    else:
      for offset in 0..<cycleLength:
        if wantedPerm[cycleNodes[offset]] != cycleNodes[(offset + rotation) mod cycleLength]:
          impossible = true
          break
    if impossible:
      break
    if not saturated:
      let commonDivisor = gcdValue(modulusValue, cycleLength)
      var difference = (rotation - residueValue) mod commonDivisor
      if difference < 0:
        difference += commonDivisor
      if difference != 0:
        impossible = true
      else:
        let reducedLength = cycleLength div commonDivisor
        if reducedLength > 1:
          let reducedModulus = modulusValue div commonDivisor
          var rightSide = ((rotation - residueValue) div commonDivisor) mod reducedLength
          if rightSide < 0:
            rightSide += reducedLength
          let inverse = modInverse(reducedModulus mod reducedLength, reducedLength)
          let step = (rightSide * inverse) mod reducedLength
          residueValue = residueValue + modulusValue * step
        modulusValue = modulusValue * reducedLength
        if modulusValue > answerLimit:
          saturated = true
    else:
      if residueValue mod cycleLength != rotation mod cycleLength:
        impossible = true
    if impossible:
      break
  if impossible:
    outputBuffer.add "-1\n"
  else:
    outputBuffer.add $residueValue
    outputBuffer.add '\n'

stdout.write outputBuffer

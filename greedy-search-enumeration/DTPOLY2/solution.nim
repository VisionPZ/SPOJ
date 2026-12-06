{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const wheelResidues = [1, 7, 11, 13, 17, 19, 23, 29]
const wheelGaps = [6, 4, 2, 4, 2, 4, 6, 2]

proc mulmod128(leftValue, rightValue, modulusValue: uint64): uint64 {.importc: "mulmod128_c", nodecl.}
{.emit: """
static inline unsigned long long mulmod128_c(unsigned long long leftValue, unsigned long long rightValue, unsigned long long modulusValue) {
  return (unsigned long long)(((__int128)leftValue * (__int128)rightValue) % (__int128)modulusValue);
}
""".}

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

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

proc powerMod(baseValue, exponentValue, modulusValue: uint64): uint64 =
  var powerResult = 1'u64
  var currentBase = baseValue mod modulusValue
  var currentExponent = exponentValue
  while currentExponent > 0'u64:
    if (currentExponent and 1'u64) == 1'u64:
      powerResult = mulmod128(powerResult, currentBase, modulusValue)
    currentExponent = currentExponent shr 1
    if currentExponent > 0'u64:
      currentBase = mulmod128(currentBase, currentBase, modulusValue)
  return powerResult

proc primeFactorCount(factorialArgument, primeValue: int): int =
  var totalCount = 0
  var primePower = primeValue
  while primePower <= factorialArgument:
    totalCount += factorialArgument div primePower
    if primePower > factorialArgument div primeValue:
      break
    primePower *= primeValue
  return totalCount

proc integerFactorCount(value, primeValue: int): int =
  var remaining = value
  var totalCount = 0
  while remaining mod primeValue == 0:
    remaining = remaining div primeValue
    totalCount += 1
  return totalCount

proc buildWheelRank(): array[30, int] =
  for index in 0 .. 29:
    result[index] = -1
  for index in 0 .. 7:
    result[wheelResidues[index]] = index

proc firstPrimeAbove(primeValues: seq[uint32], bound: int): int =
  var low = 0
  var high = primeValues.len
  while low < high:
    let middle = (low + high) shr 1
    if int64(primeValues[middle]) <= int64(bound):
      low = middle + 1
    else:
      high = middle
  return low

proc firstSquareAbove(primeValues: seq[uint32], argument: int): int =
  var low = 0
  var high = primeValues.len
  while low < high:
    let middle = (low + high) shr 1
    let primeValue = int64(primeValues[middle])
    if primeValue * primeValue <= int64(argument):
      low = middle + 1
    else:
      high = middle
  return low

var polygonSizes = newSeq[int]()
var pieceCounts = newSeq[int]()
var moduli = newSeq[int]()
var largestArgument = 0
while scanPos < inputData.len:
  let polygonSize = nextInt(inputData, scanPos)
  let pieceCount = nextInt(inputData, scanPos)
  let modulusValue = nextInt(inputData, scanPos)
  if polygonSize == 0 and pieceCount == 0 and modulusValue == 0:
    break
  polygonSizes.add polygonSize
  pieceCounts.add pieceCount
  moduli.add modulusValue
  let upperArgument = polygonSize + pieceCount - 2
  if upperArgument > largestArgument:
    largestArgument = upperArgument

var primeValues = newSeq[uint32]()
var isComposite = newSeq[uint8](0)
if largestArgument >= 2:
  primeValues.add 2'u32
  if largestArgument >= 3:
    primeValues.add 3'u32
  if largestArgument >= 5:
    primeValues.add 5'u32
  let wheelSlots = (largestArgument div 30 + 1) * 8
  isComposite = newSeq[uint8]((wheelSlots shr 3) + 1)
  isComposite[0] = 1'u8
  let wheelRank = buildWheelRank()
  var candidateSlot = 1
  while candidateSlot < wheelSlots:
    let byteIndex = candidateSlot shr 3
    if ((isComposite[byteIndex] shr (candidateSlot and 7)) and 1'u8) == 0'u8:
      let candidate = (candidateSlot shr 3) * 30 + wheelResidues[candidateSlot and 7]
      if candidate > largestArgument:
        break
      primeValues.add uint32(candidate)
      if int64(candidate) * int64(candidate) <= int64(largestArgument):
        var steps: array[8, int]
        let candidateResidue = candidate mod 30
        for multiplierClass in 0 .. 7:
          let fromResidue = (candidateResidue * wheelResidues[multiplierClass]) mod 30
          let total = fromResidue + candidate * wheelGaps[multiplierClass]
          let toResidue = total mod 30
          steps[multiplierClass] = (total div 30) * 8 + wheelRank[toResidue] - wheelRank[fromResidue]
        var slot = ((candidate * candidate) div 30) * 8 + wheelRank[(candidate * candidate) mod 30]
        var multiplierClass = wheelRank[candidateResidue]
        while slot < wheelSlots:
          isComposite[slot shr 3] = isComposite[slot shr 3] or (1'u8 shl (slot and 7))
          slot += steps[multiplierClass]
          multiplierClass = (multiplierClass + 1) and 7
    candidateSlot += 1
isComposite.setLen 0

for caseIndex in 0 .. polygonSizes.len - 1:
  let polygonSize = polygonSizes[caseIndex]
  let pieceCount = pieceCounts[caseIndex]
  let modulusValue = uint64(moduli[caseIndex])
  var answer = 1'u64
  if pieceCount == 2:
    let numerator = (uint64(polygonSize) * uint64(polygonSize - 3)) shr 1
    answer = numerator mod modulusValue
  elif pieceCount >= 3:
    let argument = polygonSize + pieceCount - 2
    let leftArgument = pieceCount - 1
    let rightArgument = polygonSize - pieceCount - 2
    var smallBound = leftArgument
    if rightArgument > smallBound:
      smallBound = rightArgument
    let fullySmall = firstPrimeAbove(primeValues, smallBound)
    let squareSmall = firstSquareAbove(primeValues, argument)
    var fastStart = fullySmall
    if squareSmall > fastStart:
      fastStart = squareSmall
    var primeIndex = 0
    while primeIndex < fastStart:
      let primeValue = int(primeValues[primeIndex])
      if primeValue > argument:
        break
      let netExponent = primeFactorCount(argument, primeValue) -
                        2 * primeFactorCount(leftArgument, primeValue) -
                        primeFactorCount(rightArgument, primeValue) -
                        integerFactorCount(pieceCount, primeValue) -
                        integerFactorCount(polygonSize - 1, primeValue) -
                        integerFactorCount(polygonSize - 2, primeValue)
      if netExponent == 1:
        answer = mulmod128(answer, uint64(primeValue), modulusValue)
      elif netExponent > 1:
        answer = mulmod128(answer, powerMod(uint64(primeValue), uint64(netExponent), modulusValue), modulusValue)
      primeIndex += 1
    while primeIndex < primeValues.len:
      let primeValue = int(primeValues[primeIndex])
      if primeValue > argument:
        break
      var netExponent = argument div primeValue
      if pieceCount == primeValue:
        netExponent -= 1
      if (polygonSize - 1) mod primeValue == 0:
        netExponent -= 1
      if (polygonSize - 2) mod primeValue == 0:
        netExponent -= 1
      if netExponent == 1:
        answer = mulmod128(answer, uint64(primeValue), modulusValue)
      elif netExponent > 1:
        answer = mulmod128(answer, powerMod(uint64(primeValue), uint64(netExponent), modulusValue), modulusValue)
      primeIndex += 1
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const flushModThreshold = 8000000000000000000'i64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(data[pos]) - firstDigitValue
    pos += 1
  return value

proc buildMobius(maxLimit: int): seq[int8] =
  var mobius = newSeq[int8](maxLimit + 1)
  var isComposite = newSeq[bool](maxLimit + 1)
  var primes = newSeq[int](maxLimit + 1)
  var primeCount = 0
  mobius[1] = 1
  for candidate in 2..maxLimit:
    if not isComposite[candidate]:
      primes[primeCount] = candidate
      primeCount += 1
      mobius[candidate] = -1
    var primeIdx = 0
    while primeIdx < primeCount:
      let primeVal = primes[primeIdx]
      let product = candidate * primeVal
      if product > maxLimit:
        break
      isComposite[product] = true
      if candidate mod primeVal == 0:
        mobius[product] = 0
        break
      mobius[product] = -mobius[candidate]
      primeIdx += 1
  return mobius

proc intSqrt(value: int64, guess: int64): int64 =
  if value <= 0:
    return 0
  var root = guess
  if root <= 0:
    root = 1
  while true:
    let nextRoot = (root + value div root) shr 1
    if nextRoot >= root:
      return root
    root = nextRoot

proc countPairsUpTo(sqLimit: int64, maxRoot: int64, width: int64,
                    height: int64, modBase: int64,
                    mobius: seq[int8]): int64 =
  if sqLimit < 2:
    return 0
  let maxDivisor = min(width, min(height, maxRoot)).int
  let widthPlus = width + 1
  let doubleWidthPlus = 2 * widthPlus
  let doubleHeightPlus = 2 * (height + 1)
  var total: int64 = 0
  for divisor in 1..maxDivisor:
    let sign = mobius[divisor]
    if sign == 0:
      continue
    let step = int64(divisor)
    let quotient = sqLimit div (step * step)
    let rootLimit = maxRoot div step
    let maxRow = min(width div step, rootLimit)
    let maxCol = height div step
    var divisorSum: int64 = 0
    var startRow: int64 = 1
    var colLimit = maxCol
    let maxColSq = maxCol * maxCol
    if quotient > maxColSq:
      let fullRows = min(maxRow, intSqrt(quotient - maxColSq, rootLimit))
      if fullRows >= 1:
        let rowSumHalf = (fullRows * (doubleWidthPlus - step * (fullRows + 1))) shr 1
        let colSumDouble = maxCol * (doubleHeightPlus - step * (maxCol + 1))
        divisorSum = ((rowSumHalf mod modBase) * (colSumDouble mod modBase)) mod modBase
        startRow = fullRows + 1
    else:
      colLimit = rootLimit
    for rowIndex in startRow..maxRow:
      let remain = quotient - rowIndex * rowIndex
      while colLimit * colLimit > remain:
        colLimit -= 1
      if colLimit == 0:
        break
      let colSumDouble = colLimit * (doubleHeightPlus - step * (colLimit + 1))
      let rowWeight = widthPlus - step * rowIndex
      divisorSum += rowWeight * colSumDouble
      if divisorSum >= flushModThreshold:
        divisorSum = divisorSum mod modBase
    let reduced = divisorSum mod modBase
    if sign > 0:
      total += reduced
      if total >= modBase:
        total -= modBase
    else:
      total -= reduced
      if total < 0:
        total += modBase
  return total

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var width = nextInt(inputData, scanPos)
var height = nextInt(inputData, scanPos)
let minLen = nextInt(inputData, scanPos)
let maxLen = nextInt(inputData, scanPos)
let modBase = nextInt(inputData, scanPos)

if width > height:
  swap(width, height)

var answer: int64 = 0
if modBase > 1:
  if minLen == 1:
    let horizCount = (width mod modBase) * ((height + 1) mod modBase) mod modBase
    let vertCount = ((width + 1) mod modBase) * (height mod modBase) mod modBase
    answer = (horizCount + vertCount) mod modBase
  let maxDivisor = min(width, min(height, maxLen)).int
  if maxDivisor >= 1:
    let mobius = buildMobius(maxDivisor)
    let highCount = countPairsUpTo(maxLen * maxLen, maxLen, width, height,
                                   modBase, mobius)
    var lowCount: int64 = 0
    if minLen > 1:
      lowCount = countPairsUpTo(minLen * minLen - 1, minLen - 1, width, height,
                                modBase, mobius)
    var diagCount = highCount - lowCount
    if diagCount < 0:
      diagCount += modBase
    answer = (answer + diagCount) mod modBase

appendOutput($answer)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0

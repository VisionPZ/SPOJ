{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const centsScale = 100.0
const maxOverhang = 5.25
const overhangTolerance = 1e-12
const flushBlockBytes = 1 shl 17

proc buildOverhangTable(): seq[float] =
  var table: seq[float]
  table.add 0.0
  var harmonic = 0.0
  var cardCount = 1
  while harmonic < maxOverhang:
    harmonic = harmonic + 1.0 / float(cardCount + 1)
    table.add harmonic
    cardCount = cardCount + 1
  return table

proc nextCents(inputData: string, scanPos: var int, found: var bool): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  if scanPos >= inputData.len:
    found = false
    return 0
  found = true
  var cents = 0
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    let ch = inputData[scanPos]
    if ch >= '0' and ch <= '9':
      cents = cents * 10 + int(ch) - firstDigitValue
    scanPos = scanPos + 1
  return cents

proc minCards(targetCents: int, table: seq[float]): int =
  let target = float(targetCents) / centsScale
  var low = 1
  var high = table.high
  while low < high:
    let mid = (low + high) div 2
    if table[mid] + overhangTolerance >= target:
      high = mid
    else:
      low = mid + 1
  return low

let overhangs = buildOverhangTable()
var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
var outputBuffer = ""
while true:
  var hasToken = false
  let targetCents = nextCents(inputData, scanPos, hasToken)
  if not hasToken or targetCents == 0:
    break
  let needed = minCards(targetCents, overhangs)
  outputBuffer.add $needed
  outputBuffer.add " card(s)\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer

{.push checks: off.}
{.passC: "-O3".}

const
  maxPoolSize = 30
  minBoys = 4
  minGirls = 1
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

var binomial: array[maxPoolSize + 1, array[maxPoolSize + 1, int64]]

proc buildBinomialTable() =
  for row in 0..maxPoolSize:
    binomial[row][0] = 1
    binomial[row][row] = 1
    for col in 1..<row:
      binomial[row][col] = binomial[row - 1][col - 1] + binomial[row - 1][col]

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc countGroups(boyCount, girlCount, groupSize: int): int64 =
  var lowBoys = groupSize - girlCount
  if lowBoys < minBoys:
    lowBoys = minBoys
  var highBoys = groupSize - minGirls
  if highBoys > boyCount:
    highBoys = boyCount
  var ways: int64 = 0
  for chosenBoys in lowBoys..highBoys:
    ways += binomial[boyCount][chosenBoys] * binomial[girlCount][groupSize - chosenBoys]
  result = ways

proc main() =
  buildBinomialTable()
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  for caseIdx in 0..<caseCount:
    let boyCount = nextInt(inputData, scanPos)
    let girlCount = nextInt(inputData, scanPos)
    let groupSize = nextInt(inputData, scanPos)
    let ways = countGroups(boyCount, girlCount, groupSize)
    outputBuffer.add $ways
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()

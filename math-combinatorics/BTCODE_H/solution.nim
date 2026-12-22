{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  exactPowerDepth = 9
  formatBufferBytes = 64

proc cSnprintf(
  dest: cstring,
  size: csize,
  formatSpec: cstring,
  value: cdouble
): cint {.importc: "snprintf", header: "<stdio.h>", nodecl.}

proc readAllInput(): string =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  return inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitCode and charCode <= lastDigitCode:
      break
    scanPos = scanPos + 1
  if scanPos >= dataLength:
    return -1
  var parsedValue = 0
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (charCode - firstDigitCode)
    scanPos = scanPos + 1
  return parsedValue

proc powerFloat(baseValue: float64, exponentValue: int): float64 =
  var resultValue = 1.0
  var currentBase = baseValue
  var remainingExponent = exponentValue
  while remainingExponent > 0:
    if (remainingExponent and 1) == 1:
      resultValue = resultValue * currentBase
    currentBase = currentBase * currentBase
    remainingExponent = remainingExponent shr 1
  return resultValue

proc expectedTrieNodes(wordCount: int, wordLength: int): float64 =
  var expectedTotal = 1.0
  var prefixProbability = 1.0
  var levelCapacity = 1.0
  for depth in 1 .. wordLength:
    prefixProbability = prefixProbability * 0.5
    levelCapacity = levelCapacity * 2.0
    var levelExpected = 0.0
    if depth <= exactPowerDepth:
      let missProbability = powerFloat(1.0 - prefixProbability, wordCount)
      levelExpected = levelCapacity * (1.0 - missProbability)
    else:
      var seriesSum = float64(wordCount)
      var seriesTerm = float64(wordCount)
      for termIndex in 2 .. wordCount:
        seriesTerm = -seriesTerm * float64(wordCount - termIndex + 1) * prefixProbability / float64(termIndex)
        let nextSum = seriesSum + seriesTerm
        if nextSum == seriesSum:
          break
        seriesSum = nextSum
      levelExpected = seriesSum
    expectedTotal = expectedTotal + levelExpected
  return expectedTotal

proc appendFormattedLine(outputBuffer: var string, value: float64, formatBuffer: var array[formatBufferBytes, char]) =
  let writtenCount = int(cSnprintf(cast[cstring](addr formatBuffer[0]), csize(formatBufferBytes), "%.2f\n", cdouble(value)))
  for charIndex in 0 ..< writtenCount:
    outputBuffer.add(formatBuffer[charIndex])

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  if testCount <= 0:
    return
  var outputBuffer = ""
  var formatBuffer: array[formatBufferBytes, char]
  for caseIndex in 0 ..< testCount:
    let wordCount = nextInt(inputData, scanPos)
    let wordLength = nextInt(inputData, scanPos)
    if wordCount < 0 or wordLength < 0:
      break
    let expectedValue = expectedTrieNodes(wordCount, wordLength)
    appendFormattedLine(outputBuffer, expectedValue, formatBuffer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()

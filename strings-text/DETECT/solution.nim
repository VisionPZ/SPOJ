{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readAllInput(): string =
  result = ""
  var lineText = ""
  while readLine(stdin, lineText):
    result.add(lineText)
    result.add('\n')

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    result = result * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos

proc nextTokenBounds(inputData: string, scanPos: var int, startPos: var int, tokenLen: var int) =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  startPos = scanPos
  while scanPos < totalLen and inputData[scanPos] > ' ':
    inc scanPos
  tokenLen = scanPos - startPos

proc computeMaxRepeats(inputData: string, startPos: int, signalLen: int, bestLength: var seq[int]) =
  if bestLength.len <= signalLen:
    bestLength.setLen(signalLen + 1)
  for repeatCount in 1..signalLen:
    bestLength[repeatCount] = 0
  if signalLen == 0:
    return
  bestLength[1] = signalLen
  var highestRepeat = 1
  let maxPeriod = signalLen shr 1
  for period in countdown(maxPeriod, 1):
    let limit = signalLen - period
    let neededRun = highestRepeat * period
    if limit < neededRun:
      continue
    var currentRun = 0
    var maxRun = 0
    let shiftPos = startPos + period
    for idx in 0..<limit:
      let matched = int(inputData[startPos + idx] == inputData[shiftPos + idx])
      currentRun = (currentRun + 1) * matched
      if currentRun > maxRun:
        maxRun = currentRun
    if maxRun >= neededRun:
      let maxRepeat = 1 + (maxRun div period)
      for repeatCount in (highestRepeat + 1)..maxRepeat:
        bestLength[repeatCount] = repeatCount * period
      highestRepeat = maxRepeat

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var bestLength = newSeq[int](1024)
  for caseNumber in 1..testCount:
    var startPos = 0
    var signalLen = 0
    nextTokenBounds(inputData, scanPos, startPos, signalLen)
    computeMaxRepeats(inputData, startPos, signalLen, bestLength)
    outputBuffer.add("Case #")
    outputBuffer.add($caseNumber)
    outputBuffer.add(':')
    for repeatCount in 1..signalLen:
      outputBuffer.add(' ')
      outputBuffer.add($bestLength[repeatCount])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()

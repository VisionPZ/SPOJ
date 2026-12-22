{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const gameWinPoints = 4
const deucePoints = 3
const setWinGames = 6
const tiebreakWinPoints = 7
const tiebreakSetGames = 7
const minLead = 2

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc scorePoint(leaderPoints, trailerPoints, leaderGames, trailerGames,
                leaderTiebreak, trailerTiebreak: var int,
                inTiebreak, setDone: var bool): bool {.inline.} =
  if inTiebreak:
    inc leaderTiebreak
    if leaderTiebreak >= tiebreakWinPoints and
       leaderTiebreak - trailerTiebreak >= minLead:
      leaderGames = tiebreakSetGames
      setDone = true
      return true
    return false
  inc leaderPoints
  if leaderPoints >= gameWinPoints and
     leaderPoints - trailerPoints >= minLead:
    inc leaderGames
    leaderPoints = 0
    trailerPoints = 0
    if leaderGames >= setWinGames and
       leaderGames - trailerGames >= minLead:
      setDone = true
      return true
    if leaderGames == setWinGames and trailerGames == setWinGames:
      inTiebreak = true
  elif leaderPoints >= gameWinPoints and trailerPoints >= gameWinPoints:
    leaderPoints = deucePoints
    trailerPoints = deucePoints
  return false

proc flushIfNeeded(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solveCase(inputData: string, scanPos: var int, inputLength: int,
               outputBuffer: var string) =
  var nadalPoints = 0
  var djokovicPoints = 0
  var nadalGames = 0
  var djokovicGames = 0
  var nadalTiebreak = 0
  var djokovicTiebreak = 0
  var inTiebreak = false
  var setDone = false
  var winnerIsNadal = false
  while scanPos < inputLength and not setDone:
    let volleyChar = inputData[scanPos]
    inc scanPos
    if volleyChar == 'N':
      if scorePoint(nadalPoints, djokovicPoints, nadalGames, djokovicGames,
                    nadalTiebreak, djokovicTiebreak, inTiebreak, setDone):
        winnerIsNadal = true
    elif volleyChar == 'D':
      if scorePoint(djokovicPoints, nadalPoints, djokovicGames, nadalGames,
                    djokovicTiebreak, nadalTiebreak, inTiebreak, setDone):
        winnerIsNadal = false
  while scanPos < inputLength and inputData[scanPos] != '\n':
    inc scanPos
  if scanPos < inputLength:
    inc scanPos
  if not setDone:
    return
  if inTiebreak:
    if winnerIsNadal:
      outputBuffer.add("N 7 (")
      outputBuffer.add($nadalTiebreak)
      outputBuffer.add('-')
      outputBuffer.add($djokovicTiebreak)
      outputBuffer.add(")\nD 6\n")
    else:
      outputBuffer.add("D 7 (")
      outputBuffer.add($djokovicTiebreak)
      outputBuffer.add('-')
      outputBuffer.add($nadalTiebreak)
      outputBuffer.add(")\nN 6\n")
  else:
    if winnerIsNadal:
      outputBuffer.add("N ")
      outputBuffer.add($nadalGames)
      outputBuffer.add("\nD ")
      outputBuffer.add($djokovicGames)
      outputBuffer.add('\n')
    else:
      outputBuffer.add("D ")
      outputBuffer.add($djokovicGames)
      outputBuffer.add("\nN ")
      outputBuffer.add($nadalGames)
      outputBuffer.add('\n')
  flushIfNeeded(outputBuffer, false)

proc main() =
  let inputData = readAllInput()
  let inputLength = inputData.len
  var scanPos = 0
  var testCount = 0
  if not readNextInt(inputData, scanPos, testCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 0 ..< testCount:
    solveCase(inputData, scanPos, inputLength, outputBuffer)
  flushIfNeeded(outputBuffer, true)

main()

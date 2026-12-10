{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxFaceValue = 50
const maxDiceSum = 1000
const weightStride = 52
const maxTargets = 10
const maxFacesRequired = 6
const countCap: int64 = 1 shl 31

var baseWays: seq[int64]
var nextWays: seq[int64]
var dieFaces: seq[int]
var weightTable: seq[int64]
var suffixMaxTable: seq[int64]
var suffixMinTable: seq[int64]
var targetCounts: seq[int64]
var currentTotals: seq[int64]
var chosenFaces: seq[int]

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc appendOutput(text: string, outputBuffer: var string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc searchFaces(depth, lastFace, remaining, targetTotal: int): bool =
  if remaining == 0:
    for targetIndex in 0 ..< targetTotal:
      if currentTotals[targetIndex] != targetCounts[targetIndex]:
        return false
    return true
  for face in lastFace .. maxFaceValue:
    var possible = true
    for targetIndex in 0 ..< targetTotal:
      let tableIndex = targetIndex * weightStride + face
      let newTotal = currentTotals[targetIndex] + weightTable[tableIndex]
      if newTotal > targetCounts[targetIndex]:
        possible = false
        break
      let restFaces = int64(remaining - 1)
      if newTotal + restFaces * suffixMaxTable[tableIndex] < targetCounts[targetIndex]:
        possible = false
        break
      if newTotal + restFaces * suffixMinTable[tableIndex] > targetCounts[targetIndex]:
        possible = false
        break
    if not possible:
      continue
    for targetIndex in 0 ..< targetTotal:
      currentTotals[targetIndex] += weightTable[targetIndex * weightStride + face]
    chosenFaces[depth] = face
    if searchFaces(depth + 1, face, remaining - 1, targetTotal):
      return true
    for targetIndex in 0 ..< targetTotal:
      currentTotals[targetIndex] -= weightTable[targetIndex * weightStride + face]
  return false

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

baseWays.setLen(maxDiceSum + 1)
nextWays.setLen(maxDiceSum + 1)
dieFaces.setLen(maxFaceValue)
weightTable.setLen(maxTargets * weightStride)
suffixMaxTable.setLen(maxTargets * weightStride)
suffixMinTable.setLen(maxTargets * weightStride)
targetCounts.setLen(maxTargets)
currentTotals.setLen(maxTargets)
chosenFaces.setLen(maxFacesRequired)

var outputBuffer = ""
var scanPos = 0
var knownDice = nextInt(inputData, scanPos)
while knownDice != 0:
  for sumValue in 0 .. maxDiceSum:
    baseWays[sumValue] = 0'i64
  baseWays[0] = 1'i64
  for dieIndex in 0 ..< knownDice:
    let faceCount = nextInt(inputData, scanPos)
    for faceIndex in 0 ..< faceCount:
      dieFaces[faceIndex] = nextInt(inputData, scanPos)
    for sumValue in 0 .. maxDiceSum:
      nextWays[sumValue] = 0'i64
    for sumValue in 0 .. maxDiceSum:
      let ways = baseWays[sumValue]
      if ways == 0'i64:
        continue
      for faceIndex in 0 ..< faceCount:
        let reachedSum = sumValue + dieFaces[faceIndex]
        if reachedSum > maxDiceSum:
          continue
        let combinedWays = nextWays[reachedSum] + ways
        if combinedWays > countCap:
          nextWays[reachedSum] = countCap
        else:
          nextWays[reachedSum] = combinedWays
    swap baseWays, nextWays
  let facesRequired = nextInt(inputData, scanPos)
  let targetTotal = nextInt(inputData, scanPos)
  for targetIndex in 0 ..< targetTotal:
    let wantedSum = nextInt(inputData, scanPos)
    let wantedCount = nextInt(inputData, scanPos)
    targetCounts[targetIndex] = wantedCount
    for face in 1 .. maxFaceValue:
      let tableIndex = targetIndex * weightStride + face
      if wantedSum >= face and wantedSum - face <= maxDiceSum:
        weightTable[tableIndex] = baseWays[wantedSum - face]
      else:
        weightTable[tableIndex] = 0'i64
    let pastEnd = targetIndex * weightStride + maxFaceValue + 1
    suffixMaxTable[pastEnd] = 0'i64
    suffixMinTable[pastEnd] = countCap
    for face in countdown(maxFaceValue, 1):
      let tableIndex = targetIndex * weightStride + face
      let nextIndex = tableIndex + 1
      if weightTable[tableIndex] > suffixMaxTable[nextIndex]:
        suffixMaxTable[tableIndex] = weightTable[tableIndex]
      else:
        suffixMaxTable[tableIndex] = suffixMaxTable[nextIndex]
      if weightTable[tableIndex] < suffixMinTable[nextIndex]:
        suffixMinTable[tableIndex] = weightTable[tableIndex]
      else:
        suffixMinTable[tableIndex] = suffixMinTable[nextIndex]
    currentTotals[targetIndex] = 0'i64
  if searchFaces(0, 1, facesRequired, targetTotal):
    appendOutput("Final die face values are", outputBuffer)
    for faceIndex in 0 ..< facesRequired:
      outputBuffer.add ' '
      outputBuffer.add $(chosenFaces[faceIndex])
    outputBuffer.add '\n'
  else:
    appendOutput("Impossible", outputBuffer)
    outputBuffer.add '\n'
  knownDice = nextInt(inputData, scanPos)

stdout.write outputBuffer
outputBuffer.setLen 0

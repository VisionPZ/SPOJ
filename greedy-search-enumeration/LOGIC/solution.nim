{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const cellLimit = 100
const kindNone = 0
const kindAnd = 1
const kindOr = 2
const kindNot = 3
const kindInput = 4
const kindOutput = 5

proc nextLine(data: string, pos: var int): string =
  var text = ""
  while pos < data.len and data[pos] != '\n':
    text.add data[pos]
    pos += 1
  if pos < data.len: pos += 1
  return text

proc nextToken(text: string, pos: var int): string =
  while pos < text.len and text[pos] <= ' ': pos += 1
  var token = ""
  while pos < text.len and text[pos] > ' ':
    token.add text[pos]
    pos += 1
  return token

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
discard nextLine(inputData, scanPos)

var cellKinds: array[cellLimit, int]
var inputPositions: array[cellLimit, int]
var sourceCounts: array[cellLimit, int]
var targetCounts: array[cellLimit, int]
var sourceBases: array[cellLimit, int]
var targetBases: array[cellLimit, int]
var cellValues: array[cellLimit, int]
var edgeFrom: seq[int]
var edgeTo: seq[int]
var sourceList: seq[int]
var targetList: seq[int]
var inputCells: seq[int]
var outputCells: seq[int]
var evaluationOrder: seq[int]
var readyCells: seq[int]

for caseIndex in 1 .. caseCount:
  for cellIndex in 0 ..< cellLimit:
    cellKinds[cellIndex] = kindNone
    inputPositions[cellIndex] = 0
    sourceCounts[cellIndex] = 0
    targetCounts[cellIndex] = 0
    cellValues[cellIndex] = 0
  edgeFrom.setLen 0
  edgeTo.setLen 0
  inputCells.setLen 0
  outputCells.setLen 0

  while true:
    let descriptionLine = nextLine(inputData, scanPos)
    var tokenPos = 0
    let headToken = nextToken(descriptionLine, tokenPos)
    if headToken == "end": break
    if headToken == "":
      if scanPos >= inputData.len: break
      continue
    if headToken.len < 3: continue
    let cellIndex = (int(headToken[0]) - firstDigitValue) * 10 +
                    int(headToken[1]) - firstDigitValue
    case headToken[2]
    of '&': cellKinds[cellIndex] = kindAnd
    of '|': cellKinds[cellIndex] = kindOr
    of '!': cellKinds[cellIndex] = kindNot
    of 'i':
      cellKinds[cellIndex] = kindInput
      inputPositions[cellIndex] = inputCells.len
      inputCells.add cellIndex
    of 'o':
      cellKinds[cellIndex] = kindOutput
      outputCells.add cellIndex
    else: cellKinds[cellIndex] = kindNone
    while true:
      let targetToken = nextToken(descriptionLine, tokenPos)
      if targetToken == ".." or targetToken == "": break
      if targetToken.len < 2: continue
      let targetIndex = (int(targetToken[0]) - firstDigitValue) * 10 +
                        int(targetToken[1]) - firstDigitValue
      edgeFrom.add cellIndex
      edgeTo.add targetIndex

  for edgeIndex in 0 ..< edgeFrom.len:
    sourceCounts[edgeTo[edgeIndex]] += 1
    targetCounts[edgeFrom[edgeIndex]] += 1

  var sourceRun = 0
  var targetRun = 0
  for cellIndex in 0 ..< cellLimit:
    sourceBases[cellIndex] = sourceRun
    targetBases[cellIndex] = targetRun
    sourceRun += sourceCounts[cellIndex]
    targetRun += targetCounts[cellIndex]
  sourceList.setLen edgeFrom.len
  targetList.setLen edgeFrom.len
  for edgeIndex in 0 ..< edgeFrom.len:
    let fromCell = edgeFrom[edgeIndex]
    let toCell = edgeTo[edgeIndex]
    sourceList[sourceBases[toCell]] = fromCell
    sourceBases[toCell] += 1
    targetList[targetBases[fromCell]] = toCell
    targetBases[fromCell] += 1

  for cellIndex in 0 ..< cellLimit:
    sourceBases[cellIndex] = sourceBases[cellIndex] - sourceCounts[cellIndex]
    targetBases[cellIndex] = targetBases[cellIndex] - targetCounts[cellIndex]

  readyCells.setLen 0
  for cellIndex in 0 ..< cellLimit:
    if cellKinds[cellIndex] != kindNone and sourceCounts[cellIndex] == 0:
      readyCells.add cellIndex
  evaluationOrder.setLen 0
  var readyPos = 0
  while readyPos < readyCells.len:
    let cellIndex = readyCells[readyPos]
    readyPos += 1
    evaluationOrder.add cellIndex
    for edgeOffset in 0 ..< targetCounts[cellIndex]:
      let targetIndex = targetList[targetBases[cellIndex] + edgeOffset]
      sourceCounts[targetIndex] -= 1
      if sourceCounts[targetIndex] == 0:
        readyCells.add targetIndex

  let testCount = nextInt(inputData, scanPos)
  discard nextLine(inputData, scanPos)

  for testIndex in 0 ..< testCount:
    let testLine = nextLine(inputData, scanPos)
    var testBits: seq[int]
    var bitPos = 0
    while bitPos < testLine.len:
      let bitChar = testLine[bitPos]
      if bitChar == '0' or bitChar == '1':
        testBits.add int(bitChar) - firstDigitValue
      bitPos += 1
    for cellIndex in evaluationOrder:
      case cellKinds[cellIndex]
      of kindInput:
        if inputPositions[cellIndex] < testBits.len:
          cellValues[cellIndex] = testBits[inputPositions[cellIndex]]
        else:
          cellValues[cellIndex] = 0
      of kindAnd:
        let firstSource = sourceList[sourceBases[cellIndex]]
        let secondSource = sourceList[sourceBases[cellIndex] + 1]
        cellValues[cellIndex] = cellValues[firstSource] * cellValues[secondSource]
      of kindOr:
        let firstSource = sourceList[sourceBases[cellIndex]]
        let secondSource = sourceList[sourceBases[cellIndex] + 1]
        cellValues[cellIndex] = max(cellValues[firstSource], cellValues[secondSource])
      of kindNot:
        let onlySource = sourceList[sourceBases[cellIndex]]
        cellValues[cellIndex] = 1 - cellValues[onlySource]
      of kindOutput:
        let onlySource = sourceList[sourceBases[cellIndex]]
        cellValues[cellIndex] = cellValues[onlySource]
      else:
        cellValues[cellIndex] = 0
    var resultLine = ""
    for outputCell in outputCells:
      resultLine.add chr(cellValues[outputCell] + firstDigitValue)
    appendOutput(resultLine)
    outputBuffer.add '\n'
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

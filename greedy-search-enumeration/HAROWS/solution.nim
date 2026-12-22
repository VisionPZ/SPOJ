{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc nextRow(rowLength: int): seq[char] =
  result = newSeq[char](rowLength)
  var collected = 0
  while collected < rowLength:
    let symbol = inputData[scanPos]
    inc scanPos
    if symbol == '0' or symbol == '1':
      result[collected] = symbol
      inc collected

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt()
for caseIndex in 1..caseCount:
  let rowCount = nextInt()
  var rightmostOne = newSeq[int](rowCount)
  for rowIndex in 0..<rowCount:
    let row = nextRow(rowCount)
    var lastColumn = 0
    for columnIndex in 0..<rowCount:
      if row[columnIndex] == '1':
        lastColumn = columnIndex + 1
    rightmostOne[rowIndex] = lastColumn
  var swapCount = 0
  for position in 0..<rowCount:
    var chosen = position
    while chosen < rowCount and rightmostOne[chosen] > position + 1:
      inc chosen
    while chosen > position:
      let moved = rightmostOne[chosen]
      rightmostOne[chosen] = rightmostOne[chosen - 1]
      rightmostOne[chosen - 1] = moved
      dec chosen
      inc swapCount
  appendOutput("Case #")
  appendOutput($caseIndex)
  appendOutput(": ")
  appendOutput($swapCount)
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0

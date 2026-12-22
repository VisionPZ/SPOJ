{.push checks: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc firstPlayerWins(jump, rows, cols: int): bool =
  let downSteps = rows - 1
  let rightSteps = cols - 1
  if jump == 1:
    return (downSteps mod 2 == 1) or (rightSteps mod 2 == 1)
  let shorter = min(downSteps, rightSteps)
  let gap = abs(downSteps - rightSteps)
  let residue = shorter mod (jump + 1)
  if residue == jump:
    return true
  let blockIndex = shorter div (jump + 1)
  return (gap mod 2) != (blockIndex mod 2)

let caseCount = nextInt()
var outputBuffer = ""
for _ in 0..<caseCount:
  let jump = nextInt()
  let rows = nextInt()
  let cols = nextInt()
  if firstPlayerWins(jump, rows, cols):
    outputBuffer.add '+'
  else:
    outputBuffer.add '-'
  outputBuffer.add '\n'
  if outputBuffer.len > 65536:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer

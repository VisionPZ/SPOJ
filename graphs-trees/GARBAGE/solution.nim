{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc minimumMoves(rows, cols: int): int =
  if rows == 1 or cols == 1:
    let longSide = if rows > cols: rows else: cols
    result = 2 * (longSide - 1)
  else:
    let cells = rows * cols
    result = if cells mod 2 == 0: cells else: cells + 1

var outputBuffer = ""
while true:
  let rows = nextInt()
  let cols = nextInt()
  if rows == -1 and cols == -1:
    break
  let totalSeconds = 52 + 13 * rows * cols + 38 * minimumMoves(rows, cols)
  outputBuffer.add $totalSeconds
  outputBuffer.add '\n'
stdout.write outputBuffer

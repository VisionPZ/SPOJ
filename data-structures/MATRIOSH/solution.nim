{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  var sign = 1
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value * sign

var outputBuffer = ""
proc writeString(s: string) =
  outputBuffer.add s
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

const stackSize = 500000
var sizeStack: array[stackSize, int]
var sumStack: array[stackSize, int]
var stackDepth = 0

while scanPos < inputData.len:
  stackDepth = 0
  var valid = true
  var lineStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] != '\n':
    let value = nextInt(inputData, scanPos)
    if value < 0:
      let toySize = -value
      sizeStack[stackDepth] = toySize
      sumStack[stackDepth] = 0
      stackDepth += 1
    else:
      if stackDepth == 0 or sizeStack[stackDepth - 1] != value:
        valid = false
      else:
        stackDepth -= 1
        if sumStack[stackDepth] >= value:
          valid = false
        else:
          if stackDepth > 0:
            sumStack[stackDepth - 1] += value
    if not valid:
      break
  if valid and stackDepth == 0:
    writeString(":-) Matrioshka!\n")
  else:
    writeString(":-( Try again.\n")
  while scanPos < inputData.len and inputData[scanPos] != '\n':
    scanPos += 1
  if scanPos < inputData.len:
    scanPos += 1

flushOutput()
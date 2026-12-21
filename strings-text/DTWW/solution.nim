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
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc nextWordLength(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'a'..'z'}:
    inc scanPos
  result = 0
  while scanPos < inputData.len and inputData[scanPos] in {'a'..'z'}:
    inc result
    inc scanPos

var wordLength = newSeq[int](100000)
var outputBuffer = ""
var lineLimit = nextInt()
var wordCount = nextInt()
while lineLimit != -1 or wordCount != -1:
  var maximumWordLength = 0
  var totalLength = 0
  for index in 0..<wordCount:
    let length = nextWordLength()
    wordLength[index] = length
    if length > maximumWordLength:
      maximumWordLength = length
    totalLength += length
  var low = maximumWordLength
  var high = totalLength + wordCount - 1
  while low < high:
    let width = (low + high) shr 1
    var lines = 0
    var index = 0
    while index < wordCount:
      var currentLength = wordLength[index]
      inc index
      while index < wordCount and currentLength + 1 + wordLength[index] <= width:
        currentLength += 1 + wordLength[index]
        inc index
      inc lines
    if lines <= lineLimit:
      high = width
    else:
      low = width + 1
  outputBuffer.add $low
  outputBuffer.add '\n'
  lineLimit = nextInt()
  wordCount = nextInt()
stdout.write outputBuffer

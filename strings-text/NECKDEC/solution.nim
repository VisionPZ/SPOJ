{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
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

proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    result.add inputData[scanPos]
    inc scanPos

let scenarioCount = nextInt()
var outputBuffer = ""
for _ in 0..<scenarioCount:
  let text = nextToken()
  let textLength = text.len
  var factors: seq[string] = @[]
  var start = 0
  while start < textLength:
    var finish = start + 1
    var match = start
    while finish < textLength and text[match] <= text[finish]:
      if text[match] < text[finish]:
        match = start
      else:
        inc match
      inc finish
    let factorLength = finish - match
    while start <= match:
      factors.add text[start..<start + factorLength]
      start += factorLength
  var grouped: seq[string] = @[]
  var lastFactor = ""
  for factor in factors:
    if grouped.len > 0 and lastFactor == factor:
      grouped[^1] = grouped[^1] & factor
    else:
      grouped.add factor
    lastFactor = factor
  for necklace in grouped:
    outputBuffer.add '('
    outputBuffer.add necklace
    outputBuffer.add ')'
  outputBuffer.add '\n'
stdout.write outputBuffer

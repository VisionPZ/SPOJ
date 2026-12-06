{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const firstLetterValue = 97
const alphabetSize = 26

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[startPos ..< pos]

proc canEmbed(pattern, source: string, copies: int): bool =
  if copies == 0: return true
  var sourcePos = 0
  for wanted in pattern:
    var needed = copies
    while needed > 0 and sourcePos < source.len:
      if source[sourcePos] == wanted: needed -= 1
      sourcePos += 1
    if needed > 0: return false
  return true

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let pattern = nextToken(inputData, scanPos)
  let source = nextToken(inputData, scanPos)
  var patternFreq = repeat(0, alphabetSize)
  var sourceFreq = repeat(0, alphabetSize)
  for wanted in pattern:
    patternFreq[int(wanted) - firstLetterValue] += 1
  for seen in source:
    sourceFreq[int(seen) - firstLetterValue] += 1
  var upperBound = source.len div pattern.len
  for letter in 0 ..< alphabetSize:
    if patternFreq[letter] > 0:
      let ratio = sourceFreq[letter] div patternFreq[letter]
      if ratio < upperBound: upperBound = ratio
  var lowerBound = 0
  while lowerBound < upperBound:
    let middle = (lowerBound + upperBound + 1) div 2
    if canEmbed(pattern, source, middle):
      lowerBound = middle
    else:
      upperBound = middle - 1
  appendOutput($lowerBound)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

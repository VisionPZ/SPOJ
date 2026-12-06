{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const allBits = not 0'u64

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  result = ""
  while pos < data.len and data[pos] > ' ':
    result.add data[pos]
    pos += 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc wildcardMatch(pattern: string, text: string): bool =
  let wordCount = text.len div 64 + 1
  var charMask = newSeq[uint64](26 * wordCount)
  for textPos in 0 ..< text.len:
    let charIndex = int(text[textPos]) - 97
    let slot = charIndex * wordCount + (textPos + 1) div 64
    charMask[slot] = charMask[slot] or (1'u64 shl ((textPos + 1) and 63))
  var current = newSeq[uint64](wordCount)
  var following = newSeq[uint64](wordCount)
  current[0] = 1'u64
  for patternPos in 0 ..< pattern.len:
    let token = pattern[patternPos]
    if token == '*':
      var startWord = -1
      var startBit = 0
      for wordIndex in 0 ..< wordCount:
        if current[wordIndex] != 0'u64:
          startWord = wordIndex
          while (current[wordIndex] and (1'u64 shl startBit)) == 0'u64:
            startBit += 1
          break
      if startWord < 0:
        return false
      for wordIndex in 0 ..< startWord:
        following[wordIndex] = 0'u64
      following[startWord] = allBits shl startBit
      for wordIndex in startWord + 1 ..< wordCount:
        following[wordIndex] = allBits
    elif token == '?':
      var carry = 0'u64
      var alive = 0'u64
      for wordIndex in 0 ..< wordCount:
        let word = current[wordIndex]
        let shifted = word or (word shl 1) or carry
        following[wordIndex] = shifted
        carry = word shr 63
        alive = alive or shifted
      if alive == 0'u64:
        return false
    else:
      let base = (int(token) - 97) * wordCount
      var carry = 0'u64
      var alive = 0'u64
      for wordIndex in 0 ..< wordCount:
        let word = current[wordIndex]
        let shifted = ((word shl 1) or carry) and charMask[base + wordIndex]
        following[wordIndex] = shifted
        carry = word shr 63
        alive = alive or shifted
      if alive == 0'u64:
        return false
    swap(current, following)
  return ((current[text.len div 64] shr (text.len and 63)) and 1'u64) != 0'u64

let testCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. testCount - 1:
  let language = nextToken(inputData, scanPos)
  let subject = nextToken(inputData, scanPos)
  if wildcardMatch(language, subject):
    appendOutput("Yes\n")
  else:
    appendOutput("No\n")
stdout.write outputBuffer
outputBuffer.setLen 0

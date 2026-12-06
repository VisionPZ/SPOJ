{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const impossibleText = "impossible"

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

proc nextDigits(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    scanPos = scanPos + 1
  return inputData.substr(tokenStart, scanPos - 1)

proc removeSmallest(kept: var array[10, int], residueDigits: array[3, int], removeCount: int): bool =
  var trial = kept
  var remaining = removeCount
  for residueIndex in 0 .. 2:
    let digitValue = residueDigits[residueIndex]
    while remaining > 0 and trial[digitValue] > 0:
      trial[digitValue] = trial[digitValue] - 1
      remaining = remaining - 1
  if remaining > 0: return false
  kept = trial
  return true

proc divisibleByFifteen(text: string): bool =
  var remainder = 0
  for character in text:
    remainder = (remainder * 10 + int(character) - firstDigitValue) mod 15
  return remainder == 0

proc betterCandidate(candidate: string, best: string): bool =
  if best == impossibleText: return true
  if candidate.len != best.len: return candidate.len > best.len
  return candidate > best

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
let classOne = [1, 4, 7]
let classTwo = [2, 5, 8]
var outputBuffer = ""
for caseIndex in 0 ..< caseCount:
  let digitString = nextDigits(inputData, scanPos)
  var counts: array[10, int]
  for character in digitString:
    counts[int(character) - firstDigitValue] = counts[int(character) - firstDigitValue] + 1
  var best = impossibleText
  for endDigit in [0, 5]:
    if counts[endDigit] == 0: continue
    var kept = counts
    kept[endDigit] = kept[endDigit] - 1
    var sumRemainder = 0
    for digitValue in 0 .. 9:
      sumRemainder = (sumRemainder + digitValue * kept[digitValue]) mod 3
    let targetRemainder = (3 - endDigit mod 3) mod 3
    let changeRemainder = (sumRemainder - targetRemainder + 3) mod 3
    var feasible = true
    if changeRemainder == 1:
      var trial = kept
      if removeSmallest(trial, classOne, 1):
        kept = trial
      elif removeSmallest(trial, classTwo, 2):
        kept = trial
      else:
        feasible = false
    elif changeRemainder == 2:
      var trial = kept
      if removeSmallest(trial, classTwo, 1):
        kept = trial
      elif removeSmallest(trial, classOne, 2):
        kept = trial
      else:
        feasible = false
    if not feasible: continue
    var candidate = ""
    for digitValue in countdown(9, 0):
      for repeatIndex in 0 ..< kept[digitValue]:
        candidate.add char(firstDigitValue + digitValue)
    candidate.add char(firstDigitValue + endDigit)
    var firstNonZero = 0
    while firstNonZero < candidate.len - 1 and candidate[firstNonZero] == '0':
      firstNonZero = firstNonZero + 1
    let stripped = candidate.substr(firstNonZero)
    if divisibleByFifteen(stripped) and betterCandidate(stripped, best):
      best = stripped
  outputBuffer.add best
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer

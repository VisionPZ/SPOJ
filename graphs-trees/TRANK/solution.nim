{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const letterBase = 65
const rankingLength = 5
const encodedCount = 3125
const flushBlockBytes = 1 shl 18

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
  var token = ""
  while pos < data.len and data[pos] > ' ':
    token.add data[pos]
    pos += 1
  return token

var candidates: seq[string]
var rankByCode: array[encodedCount, int]
var positionTable: array[120, array[rankingLength, int]]
var distanceTable: array[120, array[120, int]]

for encoded in 0..<encodedCount:
  var value = encoded
  var digits: array[rankingLength, int]
  var allDifferent = true
  for reverseIndex in 0..<rankingLength:
    digits[rankingLength - 1 - reverseIndex] = value mod rankingLength
    value = value div rankingLength
  for leftIndex in 0..<rankingLength:
    for rightIndex in leftIndex + 1..<rankingLength:
      if digits[leftIndex] == digits[rightIndex]: allDifferent = false
  if not allDifferent: continue
  var ranking = ""
  for positionIndex in 0..<rankingLength:
    ranking.add chr(digits[positionIndex] + letterBase)
  rankByCode[encoded] = candidates.len
  for positionIndex in 0..<rankingLength:
    positionTable[candidates.len][digits[positionIndex]] = positionIndex
  candidates.add ranking

for leftIndex in 0..<candidates.len:
  for rightIndex in 0..<candidates.len:
    var disagreements = 0
    for firstTeam in 0..<rankingLength:
      for secondTeam in firstTeam + 1..<rankingLength:
        let leftOrder = positionTable[leftIndex][firstTeam] < positionTable[leftIndex][secondTeam]
        let rightOrder = positionTable[rightIndex][firstTeam] < positionTable[rightIndex][secondTeam]
        if leftOrder != rightOrder: disagreements += 1
    distanceTable[leftIndex][rightIndex] = disagreements

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""

while true:
  let voterCount = nextInt(inputData, scanPos)
  if voterCount == 0: break
  var voterIndices = newSeq[int](voterCount)
  for voterIndex in 0..<voterCount:
    let token = nextToken(inputData, scanPos)
    var encoded = 0
    for character in token:
      encoded = encoded * rankingLength + (int(character) - letterBase)
    voterIndices[voterIndex] = rankByCode[encoded]
  var bestValue = high(int)
  var bestIndex = 0
  for candidateIndex in 0..<candidates.len:
    var value = 0
    for voterIndex in 0..<voterCount:
      value += distanceTable[candidateIndex][voterIndices[voterIndex]]
    if value < bestValue:
      bestValue = value
      bestIndex = candidateIndex
  outputBuffer.add candidates[bestIndex]
  outputBuffer.add " is the median ranking with value "
  outputBuffer.add $bestValue
  outputBuffer.add ".\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0

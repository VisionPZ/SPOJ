{.push checks: off.}
{.passC: "-O3".}

const modulus = 10009
const letterCount = 26
const firstLetterCode = 97
const maxTermLength = 4
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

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
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos

proc blockMoment(blockPositions: seq[int], termLetters: seq[int],
                 wordCounts: seq[array[letterCount, int]]): int =
  var total = 0
  for wordIndex in 0 ..< wordCounts.len:
    var product = 1
    for position in blockPositions:
      product = (product * wordCounts[wordIndex][termLetters[position]]) mod modulus
    total = (total + product) mod modulus
  total

proc accumulatePartitions(index: int, termLetters: seq[int],
                          wordCounts: seq[array[letterCount, int]],
                          blocks: var seq[seq[int]],
                          coefficientBySize: var array[maxTermLength + 1, int]) =
  if index == termLetters.len:
    var weight = 1
    for blockPositions in blocks:
      weight = (weight * blockMoment(blockPositions, termLetters, wordCounts)) mod modulus
    coefficientBySize[blocks.len] = (coefficientBySize[blocks.len] + weight) mod modulus
    return
  for blockIndex in 0 ..< blocks.len:
    blocks[blockIndex].add index
    accumulatePartitions(index + 1, termLetters, wordCounts, blocks, coefficientBySize)
    blocks[blockIndex].setLen(blocks[blockIndex].len - 1)
  blocks.add @[index]
  accumulatePartitions(index + 1, termLetters, wordCounts, blocks, coefficientBySize)
  blocks.setLen(blocks.len - 1)

proc addTerm(termLetters: seq[int], maxDegree: int, wordCount: int,
             wordCounts: seq[array[letterCount, int]],
             answerByDegree: var seq[int]) =
  var coefficientBySize: array[maxTermLength + 1, int]
  for size in 0 .. maxTermLength:
    coefficientBySize[size] = 0
  var blocks: seq[seq[int]] = @[]
  accumulatePartitions(0, termLetters, wordCounts, blocks, coefficientBySize)
  for groupSize in 1 .. termLetters.len:
    if coefficientBySize[groupSize] == 0:
      continue
    for degree in 1 .. maxDegree:
      if groupSize > degree:
        continue
      var falling = 1
      for step in 0 ..< groupSize:
        falling = (falling * (degree - step)) mod modulus
      var powerOfWords = 1
      for step in 0 ..< (degree - groupSize):
        powerOfWords = (powerOfWords * wordCount) mod modulus
      let termValue = (((coefficientBySize[groupSize] * falling) mod modulus) * powerOfWords) mod modulus
      answerByDegree[degree] = (answerByDegree[degree] + termValue) mod modulus

let caseCount = nextInt()
var outputBuffer = ""
for caseIndex in 1 .. caseCount:
  let expression = nextToken()
  let maxDegree = nextInt()
  let wordCount = nextInt()
  var wordCounts = newSeq[array[letterCount, int]](wordCount)
  for wordIndex in 0 ..< wordCount:
    let word = nextToken()
    for ch in word:
      inc wordCounts[wordIndex][int(ch) - firstLetterCode]
  var answerByDegree = newSeq[int](maxDegree + 1)
  var termLetters: seq[int] = @[]
  for ch in expression:
    if ch == '+':
      addTerm(termLetters, maxDegree, wordCount, wordCounts, answerByDegree)
      termLetters = @[]
    else:
      termLetters.add(int(ch) - firstLetterCode)
  addTerm(termLetters, maxDegree, wordCount, wordCounts, answerByDegree)
  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ":"
  for degree in 1 .. maxDegree:
    outputBuffer.add ' '
    outputBuffer.add $answerByDegree[degree]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0

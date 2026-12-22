{.push checks: off.}
{.passC: "-O3".}

const modulus = 1000003
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

let caseCount = nextInt()
var boardSizes = newSeq[int](caseCount)
var largestBoard = 0
for index in 0..<caseCount:
  let boardSize = nextInt()
  boardSizes[index] = boardSize
  if boardSize > largestBoard:
    largestBoard = boardSize

let maxStep = largestBoard - 1
var modularInverse = newSeq[int](maxStep + 2)
var pathCount = newSeq[int](maxStep + 2)
pathCount[0] = 1
if maxStep >= 1:
  modularInverse[1] = 1
  pathCount[1] = 3
for step in 2..maxStep:
  modularInverse[step] = (modulus - (modulus div step) * modularInverse[modulus mod step] mod modulus) mod modulus
  let oddTerm = (3 * (2 * step - 1)) mod modulus
  var current = (oddTerm * pathCount[step - 1]) mod modulus
  let evenTerm = ((step - 1) * pathCount[step - 2]) mod modulus
  current = current - evenTerm
  if current < 0:
    current = current + modulus
  pathCount[step] = (current * modularInverse[step]) mod modulus

var outputBuffer = ""
for index in 0..<caseCount:
  outputBuffer.add $pathCount[boardSizes[index] - 1]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0

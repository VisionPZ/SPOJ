{.push checks: off.}
{.passC: "-O3".}

const maxNumber = 1000000
const everyNth = 9
const firstPrintedIndex = 8
const maxDivisorValue = 300
const flushBlockBytes = 1 shl 18

var divisorCount = newSeq[int16](maxNumber + 1)
for divisorValue in 1 .. maxNumber:
  var multipleValue = divisorValue
  while multipleValue <= maxNumber:
    divisorCount[multipleValue] = divisorCount[multipleValue] + 1
    multipleValue = multipleValue + divisorValue

var primeFlags = newSeq[bool](maxDivisorValue + 1)
for value in 2 .. maxDivisorValue:
  primeFlags[value] = true
for value in 2 .. maxDivisorValue:
  if primeFlags[value]:
    var multipleValue = value * value
    while multipleValue <= maxDivisorValue:
      primeFlags[multipleValue] = false
      multipleValue = multipleValue + value

var goodDivisorCount = newSeq[bool](maxDivisorValue + 1)
for firstPrime in 2 .. maxDivisorValue:
  if not primeFlags[firstPrime]: continue
  for secondPrime in firstPrime + 1 .. maxDivisorValue:
    if primeFlags[secondPrime] and firstPrime * secondPrime <= maxDivisorValue:
      goodDivisorCount[firstPrime * secondPrime] = true

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var outputBuffer = ""
var matchIndex = 0
for numberValue in 1 .. maxNumber:
  if goodDivisorCount[int(divisorCount[numberValue])]:
    if matchIndex mod everyNth == firstPrintedIndex:
      outputBuffer.add $numberValue
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
    matchIndex = matchIndex + 1
stdout.write outputBuffer

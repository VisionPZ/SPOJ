{.push checks: off.}
{.passC: "-O3".}

import math

const flushBlockBytes = 1 shl 17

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

let testCount = nextInt(inputData, scanPos)
var lowerBounds = newSeq[int32](testCount)
var upperBounds = newSeq[int32](testCount)
var answers = newSeq[int64](testCount)
var activeOrder = newSeq[int](0)
var maxUpper = 0
for queryIndex in 0 .. testCount - 1:
  let lower = nextInt(inputData, scanPos)
  let upper = nextInt(inputData, scanPos)
  lowerBounds[queryIndex] = int32(lower)
  upperBounds[queryIndex] = int32(upper)
  if 2 * int64(lower) * int64(lower) > int64(upper) * int64(upper):
    discard
  else:
    activeOrder.add queryIndex
    if upper > maxUpper:
      maxUpper = upper

for orderIndex in 1 .. activeOrder.len - 1:
  let current = activeOrder[orderIndex]
  var insertPos = orderIndex - 1
  while insertPos >= 0 and upperBounds[activeOrder[insertPos]] > upperBounds[current]:
    activeOrder[insertPos + 1] = activeOrder[insertPos]
    insertPos -= 1
  activeOrder[insertPos + 1] = current

let parameterLimit = int(sqrt(float(maxUpper))) + 2
var smallestFactor = newSeq[int32](parameterLimit + 1)
for value in 2 .. parameterLimit:
  if smallestFactor[value] == 0:
    smallestFactor[value] = int32(value)
    var multiple = value * value
    while multiple <= parameterLimit:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = int32(value)
      multiple += value

var blockedAt = newSeq[int32](parameterLimit + 1)
var currentStamp: int32 = 0
var legParameter = 2
while legParameter * legParameter + 1 <= maxUpper:
  let squareLeg = legParameter * legParameter
  let remaining = maxUpper - squareLeg
  var otherLimit = int(sqrt(float(remaining)))
  while (otherLimit + 1) * (otherLimit + 1) <= remaining:
    otherLimit += 1
  while otherLimit * otherLimit > remaining:
    otherLimit -= 1
  if otherLimit >= legParameter:
    otherLimit = legParameter - 1
  if otherLimit >= 1:
    currentStamp += 1
    var factorValue = legParameter
    while factorValue > 1:
      let prime = int(smallestFactor[factorValue])
      if prime > 2:
        var multiple = prime
        while multiple <= otherLimit:
          blockedAt[multiple] = currentStamp
          multiple += prime
      while factorValue mod prime == 0:
        factorValue = factorValue div prime
    var otherParameter = 1 + (legParameter and 1)
    while otherParameter <= otherLimit:
      if blockedAt[otherParameter] != currentStamp:
        let hypotenuse = squareLeg + otherParameter * otherParameter
        let firstLeg = squareLeg - otherParameter * otherParameter
        let secondLeg = 2 * legParameter * otherParameter
        let smallLeg = if firstLeg < secondLeg: firstLeg else: secondLeg
        var orderIndex = activeOrder.len - 1
        while orderIndex >= 0:
          let query = activeOrder[orderIndex]
          let upper = int(upperBounds[query])
          if hypotenuse > upper:
            break
          let lowerMinusOne = int(lowerBounds[query]) - 1
          let firstMultiple = if lowerMinusOne == 0: 1 else: lowerMinusOne div smallLeg + 1
          let lastMultiple = upper div hypotenuse
          if lastMultiple >= firstMultiple:
            answers[query] = answers[query] + int64(lastMultiple - firstMultiple + 1)
          orderIndex -= 1
      otherParameter += 2
  legParameter += 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for queryIndex in 0 .. testCount - 1:
  appendOutput($answers[queryIndex])
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0

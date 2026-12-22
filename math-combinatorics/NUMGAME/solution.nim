{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import math

const maxValue = 1_000_000
const maxCaseCount = 250
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc floorSqrt(value: int64): int64 =
  if value <= 0:
    return 0
  var root = int64(sqrt(float(value)))
  while (root + 1) * (root + 1) <= value:
    inc root
  while root * root > value:
    dec root
  root

proc beattyPhi(index: int): int64 =
  let position = int64(index)
  (position + floorSqrt(5 * position * position)) div 2

proc hValue(index: int): int64 =
  beattyPhi(index) - int64(index)

var prefixF: array[maxValue + 1, int64]
var searchHigh = 0

proc firstFGe(target: int64): int =
  var low = 0
  var high = searchHigh
  while low < high:
    let middle = (low + high) div 2
    if beattyPhi(middle) >= target:
      high = middle
    else:
      low = middle + 1
  low

proc firstHGe(target: int64): int =
  var low = 0
  var high = searchHigh
  while low < high:
    let middle = (low + high) div 2
    if hValue(middle) >= target:
      high = middle
    else:
      low = middle + 1
  low

proc sumF(left, right: int): int64 =
  if right < left:
    return 0
  prefixF[right] - prefixF[left - 1]

proc sumIntegers(left, right: int): int64 =
  if right < left:
    return 0
  (int64(left) + int64(right)) * int64(right - left + 1) div 2

proc countLosing(a1, a2, b1, b2: int): int64 =
  let firstAboveB = firstFGe(int64(b2) + 1)
  let firstHReachB = firstHGe(int64(b1) - 1)
  var losing: int64 = 0
  let oneEnd = min(a2, min(firstAboveB, firstHReachB) - 1)
  if oneEnd >= a1:
    let oneStart = max(a1, firstFGe(int64(b1)))
    if oneStart <= oneEnd:
      let itemCount = int64(oneEnd - oneStart + 1)
      losing += sumF(oneStart, oneEnd) - itemCount * (int64(b1) - 1)
  if firstAboveB < firstHReachB:
    let middleLeft = max(a1, firstAboveB)
    let middleRight = min(a2, firstHReachB - 1)
    if middleLeft <= middleRight:
      losing += int64(middleRight - middleLeft + 1) * int64(b2 - b1 + 1)
  if firstHReachB < firstAboveB:
    let middleLeft = max(a1, firstHReachB)
    let middleRight = min(a2, firstAboveB - 1)
    if middleLeft <= middleRight:
      losing += sumIntegers(middleLeft, middleRight)
  let fourLeft = max(a1, max(firstAboveB, firstHReachB))
  if fourLeft <= a2:
    let fourEnd = min(a2, firstHGe(int64(b2)) - 1)
    if fourEnd >= fourLeft:
      let itemCount = int64(fourEnd - fourLeft + 1)
      losing += itemCount * int64(b2) - (sumF(fourLeft, fourEnd) - sumIntegers(fourLeft, fourEnd))
  losing

var leftA: array[maxCaseCount, int]
var rightA: array[maxCaseCount, int]
var leftB: array[maxCaseCount, int]
var rightB: array[maxCaseCount, int]

let caseCount = nextInt()
var largestBound = 0
for caseIndex in 0..<caseCount:
  leftA[caseIndex] = nextInt()
  rightA[caseIndex] = nextInt()
  leftB[caseIndex] = nextInt()
  rightB[caseIndex] = nextInt()
  largestBound = max(largestBound, max(rightA[caseIndex], rightB[caseIndex]))

for index in 1..largestBound:
  prefixF[index] = prefixF[index - 1] + beattyPhi(index)
searchHigh = largestBound + 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for caseIndex in 0..<caseCount:
  let totalPositions = int64(rightA[caseIndex] - leftA[caseIndex] + 1) *
                       int64(rightB[caseIndex] - leftB[caseIndex] + 1)
  let losingPositions = countLosing(leftA[caseIndex], rightA[caseIndex],
                                    leftB[caseIndex], rightB[caseIndex])
  appendOutput("Case #")
  appendOutput($(caseIndex + 1))
  appendOutput(": ")
  appendOutput($(totalPositions - losingPositions))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

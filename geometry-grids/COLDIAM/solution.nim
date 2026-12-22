{.push checks: off.}
{.passC: "-O3".}

import math
import strutils

type
  Diamond = object
    x, y: float64
  ChainCircle = object
    centerX, centerY, radius: float64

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
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc encloses(circle: ChainCircle, diamond: Diamond): bool =
  if circle.radius < 0.0:
    return false
  let deltaX = diamond.x - circle.centerX
  let deltaY = diamond.y - circle.centerY
  deltaX * deltaX + deltaY * deltaY <= circle.radius * circle.radius + 1e-7

proc diameterCircle(first, second: Diamond): ChainCircle =
  result.centerX = (first.x + second.x) / 2.0
  result.centerY = (first.y + second.y) / 2.0
  let deltaX = first.x - second.x
  let deltaY = first.y - second.y
  result.radius = sqrt(deltaX * deltaX + deltaY * deltaY) / 2.0

proc farthestPairCircle(first, second, third: Diamond): ChainCircle =
  let firstSecond = (first.x - second.x) * (first.x - second.x) + (first.y - second.y) * (first.y - second.y)
  let firstThird = (first.x - third.x) * (first.x - third.x) + (first.y - third.y) * (first.y - third.y)
  let secondThird = (second.x - third.x) * (second.x - third.x) + (second.y - third.y) * (second.y - third.y)
  if firstSecond >= firstThird and firstSecond >= secondThird:
    return diameterCircle(first, second)
  if firstThird >= secondThird:
    return diameterCircle(first, third)
  return diameterCircle(second, third)

proc boundaryCircle(first, second, third: Diamond): ChainCircle =
  let firstX = first.x
  let firstY = first.y
  let secondX = second.x
  let secondY = second.y
  let thirdX = third.x
  let thirdY = third.y
  let determinant = 2.0 * (firstX * (secondY - thirdY) + secondX * (thirdY - firstY) + thirdX * (firstY - secondY))
  if abs(determinant) < 1e-12:
    return farthestPairCircle(first, second, third)
  let firstSq = firstX * firstX + firstY * firstY
  let secondSq = secondX * secondX + secondY * secondY
  let thirdSq = thirdX * thirdX + thirdY * thirdY
  result.centerX = (firstSq * (secondY - thirdY) + secondSq * (thirdY - firstY) + thirdSq * (firstY - secondY)) / determinant
  result.centerY = (firstSq * (thirdX - secondX) + secondSq * (firstX - thirdX) + thirdSq * (secondX - firstX)) / determinant
  let deltaX = result.centerX - firstX
  let deltaY = result.centerY - firstY
  result.radius = sqrt(deltaX * deltaX + deltaY * deltaY)

let diamondCount = nextInt()
var diamonds: seq[Diamond] = newSeq[Diamond](diamondCount)
for index in 0..<diamondCount:
  diamonds[index].x = float64(nextInt())
  diamonds[index].y = float64(nextInt())

var shuffleState = 123456789'u64
proc nextShuffleValue(): uint64 =
  shuffleState = shuffleState * 6364136223846793005'u64 + 1442695040888963407'u64
  shuffleState

for index in countdown(diamondCount - 1, 1):
  let swapIndex = int(nextShuffleValue() mod uint64(index + 1))
  swap(diamonds[index], diamonds[swapIndex])

var chain = ChainCircle(centerX: 0.0, centerY: 0.0, radius: -1.0)
for outerIndex in 0..<diamondCount:
  if not encloses(chain, diamonds[outerIndex]):
    chain = ChainCircle(centerX: diamonds[outerIndex].x, centerY: diamonds[outerIndex].y, radius: 0.0)
    for middleIndex in 0..<outerIndex:
      if not encloses(chain, diamonds[middleIndex]):
        chain = diameterCircle(diamonds[outerIndex], diamonds[middleIndex])
        for innerIndex in 0..<middleIndex:
          if not encloses(chain, diamonds[innerIndex]):
            chain = boundaryCircle(diamonds[outerIndex], diamonds[middleIndex], diamonds[innerIndex])

stdout.write formatFloat(chain.radius * 2.0 * PI, ffDecimal, 2)
stdout.write '\n'

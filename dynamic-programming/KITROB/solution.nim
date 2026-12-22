{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}
import math, strutils

const maxBottles = 18
const infinity = 1e100
const decimals = 9

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

let caseCount = nextInt()
var outputBuffer = ""

var bottleX: array[maxBottles, float64]
var bottleY: array[maxBottles, float64]
var startDist: array[maxBottles, float64]
var borderDist: array[maxBottles, float64]
var betweenDist: array[maxBottles, array[maxBottles, float64]]

for _ in 0..<caseCount:
  let width = float(nextInt())
  let length = float(nextInt())
  let bottleCount = nextInt()
  for i in 0..<bottleCount:
    bottleX[i] = float(nextInt())
    bottleY[i] = float(nextInt())
  let robotX = float(nextInt())
  let robotY = float(nextInt())

  for i in 0..<bottleCount:
    let offsetX = bottleX[i] - robotX
    let offsetY = bottleY[i] - robotY
    startDist[i] = sqrt(offsetX * offsetX + offsetY * offsetY)
    borderDist[i] = min(min(bottleX[i], width - bottleX[i]),
                        min(bottleY[i], length - bottleY[i]))

  for i in 0..<bottleCount:
    for j in 0..<bottleCount:
      if i == j:
        betweenDist[i][j] = 0.0
      else:
        let gapX = bottleX[i] - bottleX[j]
        let gapY = bottleY[i] - bottleY[j]
        let viaLeft = sqrt((bottleX[i] + bottleX[j]) * (bottleX[i] + bottleX[j]) + gapY * gapY)
        let viaRight = sqrt((2.0 * width - bottleX[i] - bottleX[j]) * (2.0 * width - bottleX[i] - bottleX[j]) + gapY * gapY)
        let viaBottom = sqrt(gapX * gapX + (bottleY[i] + bottleY[j]) * (bottleY[i] + bottleY[j]))
        let viaTop = sqrt(gapX * gapX + (2.0 * length - bottleY[i] - bottleY[j]) * (2.0 * length - bottleY[i] - bottleY[j]))
        betweenDist[i][j] = min(min(viaLeft, viaRight), min(viaBottom, viaTop))

  let fullMask = (1 shl bottleCount) - 1
  var routeCost = newSeq[float64]((1 shl bottleCount) * bottleCount)
  for position in 0..<routeCost.len:
    routeCost[position] = infinity
  for i in 0..<bottleCount:
    routeCost[(1 shl i) * bottleCount + i] = startDist[i]
  for mask in 1..fullMask:
    for i in 0..<bottleCount:
      if ((mask shr i) and 1) == 1:
        let currentCost = routeCost[mask * bottleCount + i]
        if currentCost < infinity:
          for j in 0..<bottleCount:
            if ((mask shr j) and 1) == 0:
              let nextMask = mask or (1 shl j)
              let candidate = currentCost + betweenDist[i][j]
              let position = nextMask * bottleCount + j
              if candidate < routeCost[position]:
                routeCost[position] = candidate
  var answer = infinity
  for i in 0..<bottleCount:
    let candidate = routeCost[fullMask * bottleCount + i] + borderDist[i]
    if candidate < answer:
      answer = candidate
  outputBuffer.add formatFloat(answer, ffDecimal, decimals)
  outputBuffer.add '\n'

stdout.write outputBuffer

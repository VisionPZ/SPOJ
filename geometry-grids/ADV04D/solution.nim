{.push checks: off.}
{.passC: "-O3".}

import math, strutils

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

var outputBuffer = ""
let caseCount = nextInt()
for _ in 0..<caseCount:
  let xA = nextInt()
  let yA = nextInt()
  let xB = nextInt()
  let yB = nextInt()
  let xC = nextInt()
  let yC = nextInt()
  let ufoRadius = nextInt()
  let radarRange = nextInt()

  let dangerRadius = float(ufoRadius + radarRange)
  let ax = float(xA - xC)
  let ay = float(yA - yC)
  let bx = float(xB - xC)
  let by = float(yB - yC)
  let vx = bx - ax
  let vy = by - ay
  let straightLength = sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay))

  var shortestPath = straightLength
  if dangerRadius > 0.0:
    let distA = sqrt(ax * ax + ay * ay)
    let distB = sqrt(bx * bx + by * by)
    let segmentLengthSq = vx * vx + vy * vy
    var closestParam = 0.0
    if segmentLengthSq > 0.0:
      closestParam = (-(ax) * vx + (-(ay)) * vy) / segmentLengthSq
      if closestParam < 0.0: closestParam = 0.0
      elif closestParam > 1.0: closestParam = 1.0
    let closestX = ax + closestParam * vx
    let closestY = ay + closestParam * vy
    let closestDistance = sqrt(closestX * closestX + closestY * closestY)
    if closestDistance <= dangerRadius:
      var crossValue = ax * by - ay * bx
      if crossValue < 0.0:
        crossValue = -crossValue
      if crossValue == 0.0:
        crossValue = 0.0
      let angleAtC = arctan2(crossValue, ax * bx + ay * by)
      let alphaA = arccos(min(1.0, dangerRadius / distA))
      let alphaB = arccos(min(1.0, dangerRadius / distB))
      let tangentA = sqrt(max(0.0, distA * distA - dangerRadius * dangerRadius))
      let tangentB = sqrt(max(0.0, distB * distB - dangerRadius * dangerRadius))
      var nearArc = angleAtC - alphaA - alphaB
      if nearArc < 0.0: nearArc = 0.0
      var farArc = 2.0 * PI - angleAtC - alphaA - alphaB
      if farArc < 0.0: farArc = 0.0
      shortestPath = tangentA + tangentB + dangerRadius * min(nearArc, farArc)

  outputBuffer.add formatFloat(shortestPath, ffDecimal, 2)
  outputBuffer.add '\n'
stdout.write outputBuffer

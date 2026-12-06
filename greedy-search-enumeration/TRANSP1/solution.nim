{.push checks: off.}
{.passC: "-O3".}

import math
import strutils

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const negativeInfinity = -1e300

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextReal(data: string, pos: var int): float64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var wholePart = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    wholePart = wholePart * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  var fractionalPart = 0
  var fractionalDigits = 0
  if pos < data.len and data[pos] == '.':
    pos += 1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      fractionalPart = fractionalPart * 10 + int(data[pos]) - firstDigitValue
      fractionalDigits += 1
      pos += 1
  var scale = 1.0
  if fractionalDigits > 0:
    for digitIndex in 0 .. fractionalDigits - 1:
      scale = scale * 10.0
  return float64(wholePart) + float64(fractionalPart) / scale

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var nodeCount = 0
var budgetLimit = 0
var keepFactor = 0.0
var nodeCosts: seq[float64]
var parents: seq[int]
var childrenOf: seq[seq[int]]
var reachable: seq[bool]
var traversalOrder: seq[int]
var cycleNodes: seq[int]
var cyclePosition: seq[int]
var maxDepth = 0
var depthPower: seq[float64]
var keepTable: seq[seq[seq[float64]]]
var cutTable: seq[seq[float64]]

proc convolve(left, right: seq[float64], limit: int): seq[float64] =
  result = newSeq[float64](limit + 1)
  for used in 0 .. limit:
    var best = negativeInfinity
    for take in 0 .. used:
      let firstValue = left[used - take]
      let secondValue = right[take]
      if firstValue > negativeInfinity / 2 and secondValue > negativeInfinity / 2 and
          firstValue + secondValue > best:
        best = firstValue + secondValue
    result[used] = best

proc buildForest(excluded: seq[bool], budget: int) =
  keepTable = newSeq[seq[seq[float64]]](nodeCount)
  cutTable = newSeq[seq[float64]](nodeCount)
  for node in 0 .. nodeCount - 1:
    keepTable[node] = newSeq[seq[float64]](maxDepth + 1)
    cutTable[node] = newSeq[float64](budget + 1)
    for used in 0 .. budget:
      cutTable[node][used] = negativeInfinity
  for orderIndex in countdown(traversalOrder.len - 1, 0):
    let node = traversalOrder[orderIndex]
    if excluded[node]:
      continue
    for depth in 1 .. maxDepth:
      var accumulated = newSeq[float64](budget + 1)
      for used in 0 .. budget:
        accumulated[used] = negativeInfinity
      accumulated[0] = depthPower[depth] * nodeCosts[node]
      for child in childrenOf[node]:
        if excluded[child]:
          continue
        var options = newSeq[float64](budget + 1)
        for used in 0 .. budget:
          var value = cutTable[child][used]
          if depth + 1 <= maxDepth and keepTable[child][depth + 1][used] > value:
            value = keepTable[child][depth + 1][used]
          options[used] = value
        accumulated = convolve(accumulated, options, budget)
      keepTable[node][depth] = accumulated
    var accumulated = newSeq[float64](budget + 1)
    for used in 0 .. budget:
      accumulated[used] = negativeInfinity
    accumulated[0] = keepFactor * nodeCosts[node]
    for child in childrenOf[node]:
      if excluded[child]:
        continue
      var options = newSeq[float64](budget + 1)
      for used in 0 .. budget:
        var value = cutTable[child][used]
        if keepTable[child][2][used] > value:
          value = keepTable[child][2][used]
        options[used] = value
      accumulated = convolve(accumulated, options, budget)
    for used in 1 .. budget:
      cutTable[node][used] = accumulated[used - 1]

proc solveCase(): float64 =
  var best = -1.0
  let cycleLength = cycleNodes.len
  for cutPosition in 0 .. cycleLength - 1:
    var excluded = newSeq[bool](nodeCount)
    excluded[0] = true
    if cutPosition == 0:
      for index in 1 .. cycleLength - 1:
        excluded[cycleNodes[index]] = true
    else:
      for index in 1 .. cutPosition:
        excluded[cycleNodes[index]] = true
    var budget = budgetLimit - (if cutPosition > 0: 1 else: 0)
    if budget < 0:
      continue
    let activeCycleLength = if cutPosition > 0: cutPosition + 1 else: cycleLength
    var numerator = nodeCosts[0]
    if cutPosition == 0:
      for index in 1 .. cycleLength - 1:
        numerator += depthPower[cycleLength - index] * nodeCosts[cycleNodes[index]]
    else:
      for index in 1 .. cutPosition:
        numerator += depthPower[cutPosition + 1 - index] * nodeCosts[cycleNodes[index]]
    buildForest(excluded, budget)
    var combined = newSeq[float64](budget + 1)
    for used in 0 .. budget:
      combined[used] = negativeInfinity
    combined[0] = numerator
    for node in 1 .. nodeCount - 1:
      if excluded[node] or not reachable[node]:
        continue
      let parent = parents[node]
      var startDepth = 0
      if parent == 0:
        startDepth = 1
      elif cyclePosition[parent] >= 0 and (cutPosition == 0 or cyclePosition[parent] <= cutPosition):
        let exponent = if cutPosition == 0: cycleLength - cyclePosition[parent]
                       else: cutPosition + 1 - cyclePosition[parent]
        startDepth = exponent + 1
      else:
        continue
      var options = newSeq[float64](budget + 1)
      for used in 0 .. budget:
        var value = cutTable[node][used]
        if keepTable[node][startDepth][used] > value:
          value = keepTable[node][startDepth][used]
        options[used] = value
      combined = convolve(combined, options, budget)
    let denominator = 1.0 - pow(keepFactor, float64(activeCycleLength))
    for used in 0 .. budget:
      if combined[used] < negativeInfinity / 2:
        continue
      let safetyValue = combined[used] / denominator
      if safetyValue > best:
        best = safetyValue
  return best

while true:
  nodeCount = nextInt(inputData, scanPos)
  if nodeCount == 0:
    break
  budgetLimit = nextInt(inputData, scanPos)
  keepFactor = nextReal(inputData, scanPos)
  parents = newSeq[int](nodeCount)
  for node in 0 .. nodeCount - 1:
    parents[node] = nextInt(inputData, scanPos) - 1
  nodeCosts = newSeq[float64](nodeCount)
  for node in 0 .. nodeCount - 1:
    nodeCosts[node] = nextReal(inputData, scanPos)

  cycleNodes = newSeq[int](0)
  cyclePosition = newSeq[int](nodeCount)
  for node in 0 .. nodeCount - 1:
    cyclePosition[node] = -1
  cycleNodes.add 0
  while true:
    let nextNode = parents[cycleNodes[cycleNodes.len - 1]]
    if nextNode == 0:
      break
    cycleNodes.add nextNode
  for index in 0 .. cycleNodes.len - 1:
    cyclePosition[cycleNodes[index]] = index

  childrenOf = newSeq[seq[int]](nodeCount)
  for node in 1 .. nodeCount - 1:
    childrenOf[parents[node]].add node
  reachable = newSeq[bool](nodeCount)
  traversalOrder = newSeq[int](0)
  reachable[0] = true
  traversalOrder.add 0
  var queueHead = 0
  while queueHead < traversalOrder.len:
    let node = traversalOrder[queueHead]
    queueHead += 1
    for child in childrenOf[node]:
      if not reachable[child]:
        reachable[child] = true
        traversalOrder.add child

  maxDepth = 2 * nodeCount + 2
  depthPower = newSeq[float64](maxDepth + 2)
  depthPower[0] = 1.0
  for depth in 1 .. maxDepth + 1:
    depthPower[depth] = depthPower[depth - 1] * keepFactor

  let bestSafety = solveCase()
  appendOutput(formatFloat(bestSafety, ffDecimal, 2))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

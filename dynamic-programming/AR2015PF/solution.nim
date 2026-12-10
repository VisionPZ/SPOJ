{.push checks: off.}
{.passC: "-O3".}

import algorithm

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

type
  WaterState = tuple[water: int, swims: int]

proc compareWater(first, second: WaterState): int =
  if first.water < second.water: return -1
  if first.water > second.water: return 1
  return 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let padCount = nextInt(inputData, scanPos)
  let jumpDistance = nextInt(inputData, scanPos)
  var positions = newSeq[int](padCount + 2)
  for positionIndex in 0 .. padCount + 1:
    positions[positionIndex] = nextInt(inputData, scanPos)
  var gaps = newSeq[int](padCount + 1)
  var slack = newSeq[int](padCount + 1)
  for gapIndex in 0 .. padCount:
    gaps[gapIndex] = positions[gapIndex + 1] - positions[gapIndex]
  for ropeIndex in 0 .. padCount:
    slack[ropeIndex] = nextInt(inputData, scanPos) - gaps[ropeIndex]

  var suffixSlack = newSeq[int](padCount + 2)
  var suffixIndex = padCount
  while suffixIndex >= 0:
    suffixSlack[suffixIndex] = suffixSlack[suffixIndex + 1] + slack[suffixIndex]
    suffixIndex -= 1

  var frontier = newSeq[WaterState](1)
  frontier[0] = (0, 0)
  var candidates = newSeq[WaterState](0)
  var gapIndex = 0
  while gapIndex <= padCount:
    candidates.setLen 0
    let gapBase = gaps[gapIndex]
    let gapSlack = slack[gapIndex]
    for stateIndex in 0 .. frontier.len - 1:
      let water = frontier[stateIndex].water
      let swims = frontier[stateIndex].swims
      let currentGap = gapBase + min(gapSlack, water)
      let passWater = max(0, water - gapSlack)
      if currentGap <= jumpDistance:
        candidates.add((passWater, swims))
      else:
        candidates.add((passWater, swims + 1))
        if gapIndex < padCount:
          let pullAmount = currentGap - jumpDistance
          let nextWater = water - (jumpDistance - gapBase)
          if pullAmount <= suffixSlack[gapIndex + 1] - passWater:
            candidates.add((nextWater, swims))
    candidates.sort(compareWater)
    var compacted = newSeq[WaterState](0)
    var candidateIndex = 0
    while candidateIndex < candidates.len:
      let water = candidates[candidateIndex].water
      var bestSwims = candidates[candidateIndex].swims
      candidateIndex += 1
      while candidateIndex < candidates.len and candidates[candidateIndex].water == water:
        if candidates[candidateIndex].swims < bestSwims:
          bestSwims = candidates[candidateIndex].swims
        candidateIndex += 1
      if compacted.len == 0 or bestSwims < compacted[compacted.len - 1].swims:
        compacted.add((water, bestSwims))
    frontier = compacted
    gapIndex += 1

  var answer = 1 shl 29
  for stateIndex in 0 .. frontier.len - 1:
    if frontier[stateIndex].swims < answer:
      answer = frontier[stateIndex].swims
  appendOutput("Case " & $caseIndex & ": " & $answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

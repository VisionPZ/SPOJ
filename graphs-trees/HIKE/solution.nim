{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextLetter(data: string, pos: var int): char =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let letter = data[pos]
  pos += 1
  return letter

proc shortestGame(vertexCount, startFirst, startSecond, startThird: int, colors: seq[char]): int =
  let stateCount = vertexCount * vertexCount * vertexCount
  var distance = repeat(-1, stateCount)
  var queue = newSeq[int](stateCount)
  var queueHead = 0
  var queueTail = 0
  let initialState = startFirst * vertexCount * vertexCount + startSecond * vertexCount + startThird
  distance[initialState] = 0
  queue[queueTail] = initialState
  queueTail += 1
  while queueHead < queueTail:
    let state = queue[queueHead]
    queueHead += 1
    let thirdPiece = state mod vertexCount
    let secondPiece = (state div vertexCount) mod vertexCount
    let firstPiece = state div (vertexCount * vertexCount)
    if firstPiece == secondPiece and secondPiece == thirdPiece:
      return distance[state]
    let nextDistance = distance[state] + 1
    let firstColor = colors[secondPiece * vertexCount + thirdPiece]
    for target in 0..<vertexCount:
      if colors[firstPiece * vertexCount + target] == firstColor:
        let nextState = target * vertexCount * vertexCount + secondPiece * vertexCount + thirdPiece
        if distance[nextState] == -1:
          distance[nextState] = nextDistance
          queue[queueTail] = nextState
          queueTail += 1
    let secondColor = colors[firstPiece * vertexCount + thirdPiece]
    for target in 0..<vertexCount:
      if colors[secondPiece * vertexCount + target] == secondColor:
        let nextState = firstPiece * vertexCount * vertexCount + target * vertexCount + thirdPiece
        if distance[nextState] == -1:
          distance[nextState] = nextDistance
          queue[queueTail] = nextState
          queueTail += 1
    let thirdColor = colors[firstPiece * vertexCount + secondPiece]
    for target in 0..<vertexCount:
      if colors[thirdPiece * vertexCount + target] == thirdColor:
        let nextState = firstPiece * vertexCount * vertexCount + secondPiece * vertexCount + target
        if distance[nextState] == -1:
          distance[nextState] = nextDistance
          queue[queueTail] = nextState
          queueTail += 1
  return -1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""

while true:
  let vertexCount = nextInt(inputData, scanPos)
  if vertexCount == 0: break
  let startFirst = nextInt(inputData, scanPos) - 1
  let startSecond = nextInt(inputData, scanPos) - 1
  let startThird = nextInt(inputData, scanPos) - 1
  var colors = newSeq[char](vertexCount * vertexCount)
  for colorIndex in 0..<vertexCount * vertexCount:
    colors[colorIndex] = nextLetter(inputData, scanPos)
  let answer = shortestGame(vertexCount, startFirst, startSecond, startThird, colors)
  if answer < 0:
    outputBuffer.add "impossible\n"
  else:
    outputBuffer.add $answer
    outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0

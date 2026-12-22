{.push checks: off.}
{.passC: "-O3".}

import math
import strutils

const flushBlockBytes = 1 shl 16
const maxPrizes = 16
const eulerBase = 2.718281828459045
const maxStates = 1 shl maxPrizes

var inputBuffer = ""
var scanPos = 0
var outputBuffer = ""
var caseValue = newSeq[float](maxStates)

proc nextInt(inputData: string, position: var int): int =
  var cursor = position
  while cursor < inputData.len and inputData[cursor] in {' ', '\n', '\r', '\t'}:
    inc cursor
  var parsed = 0
  while cursor < inputData.len and inputData[cursor] >= '0' and inputData[cursor] <= '9':
    parsed = parsed * 10 + (int(inputData[cursor]) - 48)
    inc cursor
  position = cursor
  parsed

proc sortPrizes(prizes: var seq[int], prizeCount: int) =
  for index in 1..<prizeCount:
    let current = prizes[index]
    var hole = index - 1
    while hole >= 0 and prizes[hole] > current:
      prizes[hole + 1] = prizes[hole]
      dec hole
    prizes[hole + 1] = current

proc emitAnswer(expectedPrize, optimalDeal: float) =
  outputBuffer.add formatFloat(expectedPrize, ffDecimal, 2)
  outputBuffer.add ' '
  outputBuffer.add formatFloat(optimalDeal, ffDecimal, 2)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solveSituation(prizes: seq[int], prizeCount: int,
                    expectedPrize, optimalDeal: var float) =
  let stateCount = 1 shl prizeCount
  for index in 0..<prizeCount:
    caseValue[1 shl index] = float(prizes[index])
  for mask in 1..<stateCount:
    if (mask and (mask - 1)) == 0:
      continue
    var parentSum = 0.0
    var setCount = 0
    var lowestIndex = 0
    var highestIndex = 0
    var bitMask = 1
    for index in 0..<prizeCount:
      if (mask and bitMask) != 0:
        parentSum += caseValue[mask xor bitMask]
        if setCount == 0:
          lowestIndex = index
        highestIndex = index
        inc setCount
      bitMask = bitMask shl 1
    let continuation = parentSum / float(setCount)
    let lowestPrize = float(prizes[lowestIndex])
    let highestPrize = float(prizes[highestIndex])
    var currentValue = lowestPrize
    var offer = lowestPrize
    if highestPrize > lowestPrize:
      let prizeRange = highestPrize - lowestPrize
      let beta = (highestPrize - continuation) / prizeRange
      var offerPosition = 0.5 * (1.0 - beta)
      for _ in 0..<4:
        let exponential = exp(offerPosition)
        offerPosition -= (exponential * (offerPosition + beta) - 1.0) /
                          (exponential * (offerPosition + beta + 1.0))
      let exponential = exp(offerPosition)
      let acceptChance = (exponential - 1.0) / (eulerBase - 1.0)
      offer = lowestPrize + offerPosition * prizeRange
      currentValue = offer * acceptChance + (1.0 - acceptChance) * continuation
    caseValue[mask] = currentValue
    if mask == stateCount - 1:
      expectedPrize = currentValue
      optimalDeal = offer

proc main() =
  var line = ""
  while readLine(stdin, line):
    inputBuffer.add line
    inputBuffer.add '\n'
  let briefcaseCount = nextInt(inputBuffer, scanPos)
  for _ in 0..<briefcaseCount:
    discard nextInt(inputBuffer, scanPos)
  let situationCount = nextInt(inputBuffer, scanPos)
  var prizes = newSeq[int](maxPrizes)
  for _ in 0..<situationCount:
    let prizeCount = nextInt(inputBuffer, scanPos)
    for index in 0..<prizeCount:
      prizes[index] = nextInt(inputBuffer, scanPos)
    sortPrizes(prizes, prizeCount)
    var expectedPrize = 0.0
    var optimalDeal = 0.0
    solveSituation(prizes, prizeCount, expectedPrize, optimalDeal)
    emitAnswer(expectedPrize, optimalDeal)
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()

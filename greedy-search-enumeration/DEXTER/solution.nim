{.push checks: off.}
{.passC: "-O3".}

import strutils

const flushBlockBytes = 1 shl 17
const maxProblems = 12
const maxGroupSize = 1024

type
  ChancePair = object
    penalty: int
    chance: float64

  OutcomeSet = object
    groups: array[maxProblems + 1, array[maxGroupSize, ChancePair]]
    lens: array[maxProblems + 1, int]
    scoreProb: array[maxProblems + 1, float64]

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and ((data[pos] < '0' or data[pos] > '9') and data[pos] != '-'):
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return signValue * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var mergeBuf: array[maxGroupSize, ChancePair]

proc buildOutcomes(penalties: openArray[int], passChance: openArray[float64], problemCount: int, res: var OutcomeSet) =
  for s in 0 .. problemCount:
    res.lens[s] = 0
    res.scoreProb[s] = 0.0
  res.groups[0][0] = ChancePair(penalty: 0, chance: 1.0)
  res.lens[0] = 1
  var maxScore = 0
  for j in 0 ..< problemCount:
    let pen = penalties[j]
    if pen < 0:
      continue
    let p = passChance[j]
    if p == 0.0:
      continue
    let q = 1.0 - p
    if q == 0.0:
      for s in countdown(maxScore, 0):
        let ln = res.lens[s]
        for k in 0 ..< ln:
          res.groups[s + 1][k] = ChancePair(penalty: res.groups[s][k].penalty + pen, chance: res.groups[s][k].chance)
        res.lens[s + 1] = ln
      res.lens[0] = 0
      maxScore += 1
      continue
    for s in countdown(maxScore + 1, 0):
      let lenA = res.lens[s]
      let lenB = if s > 0: res.lens[s - 1] else: 0
      var i = 0
      var k = 0
      var outLen = 0
      while i < lenA and k < lenB:
        let penA = res.groups[s][i].penalty
        let penB = res.groups[s - 1][k].penalty + pen
        if penA < penB:
          mergeBuf[outLen] = ChancePair(penalty: penA, chance: res.groups[s][i].chance * q)
          outLen += 1
          i += 1
        elif penB < penA:
          mergeBuf[outLen] = ChancePair(penalty: penB, chance: res.groups[s - 1][k].chance * p)
          outLen += 1
          k += 1
        else:
          mergeBuf[outLen] = ChancePair(penalty: penA, chance: res.groups[s][i].chance * q + res.groups[s - 1][k].chance * p)
          outLen += 1
          i += 1
          k += 1
      while i < lenA:
        mergeBuf[outLen] = ChancePair(penalty: res.groups[s][i].penalty, chance: res.groups[s][i].chance * q)
        outLen += 1
        i += 1
      while k < lenB:
        mergeBuf[outLen] = ChancePair(penalty: res.groups[s - 1][k].penalty + pen, chance: res.groups[s - 1][k].chance * p)
        outLen += 1
        k += 1
      for idx in 0 ..< outLen:
        res.groups[s][idx] = mergeBuf[idx]
      res.lens[s] = outLen
    maxScore += 1
  for s in 0 .. problemCount:
    var sumP = 0.0
    for idx in 0 ..< res.lens[s]:
      sumP += res.groups[s][idx].chance
    res.scoreProb[s] = sumP

var dexterOutcome: OutcomeSet
var coderOutcome: OutcomeSet
var penaltyMatrix: array[256, array[maxProblems, int]]
var passChance: array[maxProblems, float64]
var suffixGreater: array[maxProblems + 1, float64]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let coderCount = nextInt(inputData, scanPos)
  let problemCount = nextInt(inputData, scanPos)
  for coderIndex in 0 ..< coderCount:
    for problemIndex in 0 ..< problemCount:
      penaltyMatrix[coderIndex][problemIndex] = nextInt(inputData, scanPos)
  for problemIndex in 0 ..< problemCount:
    passChance[problemIndex] = float64(nextInt(inputData, scanPos)) / 100.0
  buildOutcomes(penaltyMatrix[0], passChance, problemCount, dexterOutcome)
  var expectedRank = 1.0
  for coderIndex in 1 ..< coderCount:
    buildOutcomes(penaltyMatrix[coderIndex], passChance, problemCount, coderOutcome)
    var runningHigher = 0.0
    for s in countdown(problemCount, 0):
      suffixGreater[s] = runningHigher
      runningHigher += coderOutcome.scoreProb[s]
    var coderBetter = 0.0
    for s in 0 .. problemCount:
      let dProb = dexterOutcome.scoreProb[s]
      if dProb == 0.0:
        continue
      coderBetter += dProb * suffixGreater[s]
      let dLen = dexterOutcome.lens[s]
      let cLen = coderOutcome.lens[s]
      var ci = 0
      var acc = 0.0
      for di in 0 ..< dLen:
        let dPen = dexterOutcome.groups[s][di].penalty
        while ci < cLen and coderOutcome.groups[s][ci].penalty < dPen:
          acc += coderOutcome.groups[s][ci].chance
          ci += 1
        coderBetter += dexterOutcome.groups[s][di].chance * acc
    expectedRank += coderBetter
  appendOutput(formatFloat(expectedRank, ffDecimal, 4))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0

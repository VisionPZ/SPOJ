{.push checks: off.}
{.passC: "-O3".}

import math

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const dpCutoff = 128
const dpLimitCap = 2048
var dpLimit = dpCutoff
var caseBudgetMs = 250.0
const gridPoints = 2401
const halfScaleCount = 8.5

const ghNodes = [
  -3.750439717725742,
  -2.366759410734541,
  -1.154405394739968,
  0.0,
  1.154405394739968,
  2.366759410734541,
  3.750439717725742
]

const ghWeights = [
  0.000548268855972,
  0.030757123967586,
  0.240123178605013,
  0.457142857142857,
  0.240123178605013,
  0.030757123967586,
  0.000548268855972
]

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

proc nextFloat(data: string, pos: var int): float64 =
  while pos < data.len and not ((data[pos] >= '0' and data[pos] <= '9') or data[pos] == '.'):
    pos += 1
  var value = 0.0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10.0 + float64(int(data[pos]) - firstDigitValue)
    pos += 1
  if pos < data.len and data[pos] == '.':
    pos += 1
    var place = 0.1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      value += float64(int(data[pos]) - firstDigitValue) * place
      place *= 0.1
      pos += 1
  if pos < data.len and (data[pos] == 'e' or data[pos] == 'E'):
    pos += 1
    var expSign = 1
    if pos < data.len and (data[pos] == '+' or data[pos] == '-'):
      if data[pos] == '-':
        expSign = -1
      pos += 1
    var expVal = 0
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      expVal = expVal * 10 + int(data[pos]) - firstDigitValue
      pos += 1
    value *= pow(10.0, float64(expSign * expVal))
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendFixed5(value: float64) =
  var clamped = value
  if clamped < 0.0:
    clamped = 0.0
  elif clamped > 1.0:
    clamped = 1.0
  let scaled = int(round(clamped * 100000.0))
  let whole = scaled div 100000
  let frac = scaled mod 100000
  appendOutput($whole)
  outputBuffer.add '.'
  var pad = 10000
  while pad > 1 and frac < pad:
    outputBuffer.add '0'
    pad = pad div 10
  appendOutput($frac)

type
  OutcomeTable = object
    winA: seq[float64]
    winB: seq[float64]
    draw: seq[float64]
    stride: int
    limitA: int
    limitB: int

proc buildExactDp(hitProb: float64, limitA: int, limitB: int): OutcomeTable =
  let maxLimit = if limitA > limitB: limitA else: limitB
  let stride = limitB + 1
  let tableSize = (limitA + 1) * stride
  var table: OutcomeTable
  table.stride = stride
  table.limitA = limitA
  table.limitB = limitB
  table.winA = newSeq[float64](tableSize)
  table.winB = newSeq[float64](tableSize)
  table.draw = newSeq[float64](tableSize)

  var rows = newSeq[seq[float64]](maxLimit + 1)
  var rowLo = newSeq[int](maxLimit + 1)
  var rowHi = newSeq[int](maxLimit + 1)
  rows[0] = @[1.0]
  rowLo[0] = 0
  rowHi[0] = 0
  let missProb = 1.0 - hitProb
  for count in 1 .. maxLimit:
    var row = newSeq[float64](count + 1)
    let pZero = pow(missProb, float64(count))
    if pZero > 1e-300:
      row[0] = pZero
      let ratio = hitProb / missProb
      for hits in 0 .. count - 1:
        row[hits + 1] = row[hits] * float64(count - hits) / float64(hits + 1) * ratio
    else:
      let mode = int(float64(count) * hitProb)
      row[mode] = exp(lgamma(float64(count + 1)) - lgamma(float64(mode + 1)) - lgamma(float64(count - mode + 1)) + float64(mode) * ln(hitProb) + float64(count - mode) * ln(missProb))
      let ratio = hitProb / missProb
      for hits in mode .. count - 1:
        row[hits + 1] = row[hits] * float64(count - hits) / float64(hits + 1) * ratio
      var back = mode
      while back > 0:
        row[back - 1] = row[back] * float64(back) / float64(count - back + 1) / ratio
        back -= 1
    var lo = 0
    while lo < count and row[lo] < 1e-14:
      lo += 1
    var hi = count
    while hi > lo and row[hi] < 1e-14:
      hi -= 1
    rows[count] = row
    rowLo[count] = lo
    rowHi[count] = hi

  for armyA in 1 .. limitA:
    table.winA[armyA * stride] = 1.0
  for armyB in 1 .. limitB:
    table.winB[armyB] = 1.0
  table.draw[0] = 1.0

  var nextProbA = newSeq[float64](limitA + 1)
  var nextProbB = newSeq[float64](limitB + 1)

  for armyA in 1 .. limitA:
    let loA = rowLo[armyA]
    let hiA = rowHi[armyA]
    for armyB in 1 .. limitB:
      let sdBand = sqrt((1.0 - hitProb) / (3.0 + hitProb) * float64(armyA + armyB) + 1.0)
      let outIdx = armyA * stride + armyB
      if abs(float64(armyA - armyB)) > 9.0 * sdBand + 12.0:
        if armyA > armyB:
          table.winA[outIdx] = 1.0
        else:
          table.winB[outIdx] = 1.0
        continue
      let loB = rowLo[armyB]
      let hiB = rowHi[armyB]
      var nbMin = armyB - hiA
      if nbMin < 0:
        nbMin = 0
      var nbMax = armyB - loA
      if nbMax < 0:
        nbMax = 0
      for nb in nbMin .. nbMax:
        nextProbB[nb] = 0.0
      for hitsA in loA .. hiA:
        var nb = armyB - hitsA
        if nb < 0:
          nb = 0
        nextProbB[nb] += rows[armyA][hitsA]

      var naMin = armyA - hiB
      if naMin < 0:
        naMin = 0
      var naMax = armyA - loB
      if naMax < 0:
        naMax = 0
      for na in naMin .. naMax:
        nextProbA[na] = 0.0
      for hitsB in loB .. hiB:
        var na = armyA - hitsB
        if na < 0:
          na = 0
        nextProbA[na] += rows[armyB][hitsB]

      let stayProb = rows[armyA][0] * rows[armyB][0]
      let scale = 1.0 / (1.0 - stayProb)
      var totalA = 0.0
      var totalB = 0.0
      var totalD = 0.0
      for na in naMin .. naMax:
        let pa = nextProbA[na]
        if pa < 1e-16:
          continue
        let rowOffset = na * stride
        for nb in nbMin .. nbMax:
          if na == armyA and nb == armyB:
            continue
          let p = pa * nextProbB[nb]
          let idx = rowOffset + nb
          totalA += p * table.winA[idx]
          totalB += p * table.winB[idx]
          totalD += p * table.draw[idx]
      table.winA[outIdx] = totalA * scale
      table.winB[outIdx] = totalB * scale
      table.draw[outIdx] = totalD * scale
  return table

proc buildNextArmyDist(ownUnits: int, enemyUnits: int, hitProb: float64, maxCap: int): seq[float64] =
  result = newSeq[float64](maxCap + 1)
  let missProb = 1.0 - hitProb
  var mode = int(round(float64(enemyUnits) * hitProb))
  if mode < 0:
    mode = 0
  elif mode > enemyUnits:
    mode = enemyUnits
  let logMode = lgamma(float64(enemyUnits + 1)) - lgamma(float64(mode + 1)) -
                lgamma(float64(enemyUnits - mode + 1)) +
                float64(mode) * ln(hitProb) + float64(enemyUnits - mode) * ln(missProb)
  let pMode = exp(logMode)
  let ratio = hitProb / missProb
  block:
    var rem = ownUnits - mode
    if rem < 0:
      rem = 0
    if rem <= maxCap:
      result[rem] += pMode
  var cur = pMode
  var hits = mode
  while hits < enemyUnits and cur > 1e-16:
    cur = cur * float64(enemyUnits - hits) / float64(hits + 1) * ratio
    hits += 1
    var rem = ownUnits - hits
    if rem < 0:
      rem = 0
    if rem <= maxCap:
      result[rem] += cur
  cur = pMode
  hits = mode
  while hits > 0 and cur > 1e-16:
    cur = cur * float64(hits) / float64(enemyUnits - hits + 1) / ratio
    hits -= 1
    var rem = ownUnits - hits
    if rem < 0:
      rem = 0
    if rem <= maxCap:
      result[rem] += cur

proc quadWeights(coord: float64, limit: int, idxs: var array[3, int], weights: var array[3, float64]) =
  var center = int(round(coord))
  if center < 1:
    center = 1
  elif center > limit - 1:
    center = limit - 1
  let d = coord - float64(center)
  idxs[0] = center - 1
  idxs[1] = center
  idxs[2] = center + 1
  weights[0] = 0.5 * d * (d - 1.0)
  weights[1] = 1.0 - d * d
  weights[2] = 0.5 * d * (d + 1.0)

proc chooseDpLimit(hitProb: float64, armyA: int, armyB: int) =
  let largest = if armyA > armyB: armyA else: armyB
  let costScale = 4.3e-6 * sqrt(hitProb / 0.5)
  dpLimit = dpCutoff
  var candidate = dpLimitCap
  while candidate > dpCutoff:
    let cost = costScale * float64(candidate) * float64(candidate) * float64(candidate)
    if cost <= caseBudgetMs:
      dpLimit = candidate
      break
    candidate = candidate div 2
  if dpLimit > largest:
    dpLimit = largest

proc solveCase(hitProb: float64, armyA: int, armyB: int): array[3, float64] =
  if hitProb >= 1.0 - 1e-12:
    if armyA > armyB:
      return [1.0, 0.0, 0.0]
    if armyA < armyB:
      return [0.0, 1.0, 0.0]
    return [0.0, 0.0, 1.0]

  chooseDpLimit(hitProb, armyA, armyB)
  if armyA <= dpLimit and armyB <= dpLimit:
    let table = buildExactDp(hitProb, armyA, armyB)
    let idx = armyA * table.stride + armyB
    return [table.winA[idx], table.winB[idx], table.draw[idx]]

  var sumS = float64(armyA + armyB)
  let diff0 = float64(armyA - armyB)
  let sdZInf = sqrt((1.0 - hitProb) / (3.0 + hitProb) * sumS + 1.0)
  if abs(diff0) > 10.0 * sdZInf + 12.0:
    if diff0 > 0.0:
      return [1.0, 0.0, 0.0]
    return [0.0, 1.0, 0.0]

  let muA1 = float64(armyA) - float64(armyB) * hitProb
  let sdA1 = sqrt(float64(armyB) * hitProb * (1.0 - hitProb))
  let muB1 = float64(armyB) - float64(armyA) * hitProb
  let sdB1 = sqrt(float64(armyA) * hitProb * (1.0 - hitProb))
  if muA1 + 8.0 * sdA1 <= float64(dpCutoff) and muB1 + 8.0 * sdB1 <= float64(dpCutoff):
    let distA = buildNextArmyDist(armyA, armyB, hitProb, dpCutoff)
    let distB = buildNextArmyDist(armyB, armyA, hitProb, dpCutoff)
    var maxA = dpCutoff
    while maxA > 0 and distA[maxA] <= 1e-18:
      maxA -= 1
    var maxB = dpCutoff
    while maxB > 0 and distB[maxB] <= 1e-18:
      maxB -= 1
    let table = buildExactDp(hitProb, maxA, maxB)
    var winA = 0.0
    var winB = 0.0
    var draw = 0.0
    for na in 0 .. maxA:
      let pa = distA[na]
      if pa < 1e-16:
        continue
      let rowOffset = na * table.stride
      for nb in 0 .. maxB:
        let p = pa * distB[nb]
        if p < 1e-16:
          continue
        let idx = rowOffset + nb
        winA += p * table.winA[idx]
        winB += p * table.winB[idx]
        draw += p * table.draw[idx]
    return [winA, winB, draw]

  var halfSpan = halfScaleCount * sdZInf
  if halfSpan > sumS:
    halfSpan = sumS
  let zMin = diff0 - halfSpan
  let stepDz = (2.0 * halfSpan) / float64(gridPoints - 1)
  var probs = newSeq[float64](gridPoints)
  var nextProbs = newSeq[float64](gridPoints)
  probs[(gridPoints - 1) div 2] = 1.0

  var winA = 0.0
  var winB = 0.0
  var varS = 0.0
  var varD = 0.0
  var covSD = 0.0
  var muD = diff0
  var scale = 1.0
  let decay = 1.0 - hitProb
  let growth = 1.0 + hitProb
  let handoffLimit = 1.4 * float64(dpCutoff)
  let ratioZ = decay / (growth * growth)
  var kernel = newSeq[float64](gridPoints)

  while sumS > handoffLimit:
    var macroTurns = 1
    if hitProb < 0.01 and sumS > 500.0:
      let stepVarOne = hitProb * decay * sumS / (scale * scale * growth * growth)
      var needTurns = 1
      if stepVarOne > 1e-18:
        needTurns = int(ceil((1.5 * stepDz) * (1.5 * stepDz) / stepVarOne))
      var maxByH = int(0.01 / hitProb)
      if maxByH < 1:
        maxByH = 1
      var maxByS = int(ln(handoffLimit / sumS) / ln(decay))
      if maxByS < 1:
        maxByS = 1
      macroTurns = needTurns
      if macroTurns > maxByH:
        macroTurns = maxByH
      if macroTurns > maxByS:
        macroTurns = maxByS
      if macroTurns < 1:
        macroTurns = 1

    var varZStep = 0.0
    if macroTurns == 1:
      scale *= growth
      varZStep = hitProb * decay * sumS / (scale * scale)
      covSD = (decay * growth) * covSD - hitProb * decay * muD
      varS = decay * decay * varS + hitProb * decay * sumS
      varD = growth * growth * varD + hitProb * decay * sumS
      sumS *= decay
      muD *= growth
    else:
      let decPow = pow(decay, float64(macroTurns))
      let groPow = pow(growth, float64(macroTurns))
      let ratioPow = pow(ratioZ, float64(macroTurns))
      let geoZ = (1.0 - ratioPow) / (1.0 - ratioZ)
      varZStep = hitProb * decay * sumS / (scale * scale * growth * growth) * geoZ
      let geoS = (1.0 - decPow) / hitProb
      covSD = (decPow * groPow) * covSD - hitProb * decay * muD * (groPow / growth) * geoS
      varS = decPow * decPow * varS + hitProb * decay * sumS * (decPow / decay) * geoS
      scale *= groPow
      varD = groPow * groPow * varD + scale * scale * varZStep
      sumS *= decPow
      muD *= groPow

    let sdStep = sqrt(varZStep)
    let boundZ = sumS / scale
    if sdStep > 0.0:
      var radius = int(ceil(6.0 * sdStep / stepDz))
      if radius < 2:
        radius = 2
      if radius > (gridPoints - 1) div 2:
        radius = (gridPoints - 1) div 2
      var kernelSum = 0.0
      for offset in -radius .. radius:
        let dist = float64(offset) * stepDz / sdStep
        let weight = exp(-0.5 * dist * dist)
        kernel[offset + radius] = weight
        kernelSum += weight
      let invKernel = 1.0 / kernelSum
      for offset in 0 .. 2 * radius:
        kernel[offset] *= invKernel

      for idx in 0 .. gridPoints - 1:
        nextProbs[idx] = 0.0
      for idx in 0 .. gridPoints - 1:
        let mass = probs[idx]
        if mass < 1e-15:
          continue
        for offset in -radius .. radius:
          let targetIdx = idx + offset
          let targetZ = zMin + float64(targetIdx) * stepDz
          let contrib = mass * kernel[offset + radius]
          if targetZ >= boundZ:
            winA += contrib
          elif targetZ <= -boundZ:
            winB += contrib
          elif targetIdx >= 0 and targetIdx < gridPoints:
            nextProbs[targetIdx] += contrib
      var alive = 0.0
      for idx in 0 .. gridPoints - 1:
        probs[idx] = nextProbs[idx]
        alive += probs[idx]
      if alive < 1e-9:
        break

  var aliveTotal = 0.0
  for idx in 0 .. gridPoints - 1:
    aliveTotal += probs[idx]

  var draw = 0.0
  if aliveTotal > 1e-12:
    let table = buildExactDp(hitProb, dpCutoff, dpCutoff)
    let slope = if varD > 1e-12: covSD / varD else: 0.0
    var condVarS = varS - (if varD > 1e-12: covSD * covSD / varD else: 0.0)
    if condVarS < 0.0:
      condVarS = 0.0
    let condStdS = sqrt(condVarS)
    var idxA: array[3, int]
    var wtsA: array[3, float64]
    var idxB: array[3, int]
    var wtsB: array[3, float64]
    for idx in 0 .. gridPoints - 1:
      let mass = probs[idx]
      if mass < 1e-15:
        continue
      let diffVal = (zMin + float64(idx) * stepDz) * scale
      let muSCond = sumS + slope * (diffVal - muD)
      for qIdx in 0 .. 6:
        let sumVal = muSCond + ghNodes[qIdx] * condStdS
        if sumVal <= 0.0:
          draw += mass * ghWeights[qIdx]
          continue
        let aFloat = 0.5 * (sumVal + diffVal)
        let bFloat = 0.5 * (sumVal - diffVal)
        if aFloat <= 0.0 and bFloat <= 0.0:
          draw += mass * ghWeights[qIdx]
          continue
        if aFloat <= 0.0:
          winB += mass * ghWeights[qIdx]
          continue
        if bFloat <= 0.0:
          winA += mass * ghWeights[qIdx]
          continue
        if aFloat >= float64(dpCutoff) or bFloat >= float64(dpCutoff):
          var aa = int(round(aFloat))
          var bb = int(round(bFloat))
          if aa > dpCutoff: aa = dpCutoff
          if bb > dpCutoff: bb = dpCutoff
          let tIdx = aa * table.stride + bb
          let weight = mass * ghWeights[qIdx]
          winA += weight * table.winA[tIdx]
          winB += weight * table.winB[tIdx]
          draw += weight * table.draw[tIdx]
          continue
        quadWeights(aFloat, dpCutoff, idxA, wtsA)
        quadWeights(bFloat, dpCutoff, idxB, wtsB)
        let baseWeight = mass * ghWeights[qIdx]
        for ia in 0 .. 2:
          let rowOffset = idxA[ia] * table.stride
          let wa = baseWeight * wtsA[ia]
          for ib in 0 .. 2:
            let weight = wa * wtsB[ib]
            let tIdx = rowOffset + idxB[ib]
            winA += weight * table.winA[tIdx]
            winB += weight * table.winB[tIdx]
            draw += weight * table.draw[tIdx]

  if armyA == armyB:
    let sym = 0.5 * (1.0 - draw)
    if sym < 0.0:
      return [0.0, 0.0, draw]
    return [sym, sym, draw]
  return [winA, winB, draw]

let testCount = nextInt(inputData, scanPos)
caseBudgetMs = 400.0 / float64(if testCount > 0: testCount else: 1)
if caseBudgetMs > 250.0:
  caseBudgetMs = 250.0
if caseBudgetMs < 20.0:
  caseBudgetMs = 20.0
for testIndex in 0 .. testCount - 1:
  let hitProb = nextFloat(inputData, scanPos)
  let armyA = nextInt(inputData, scanPos)
  let armyB = nextInt(inputData, scanPos)
  let ans = solveCase(hitProb, armyA, armyB)
  appendFixed5(ans[0])
  outputBuffer.add ' '
  appendFixed5(ans[1])
  outputBuffer.add ' '
  appendFixed5(ans[2])
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

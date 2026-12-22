{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import strutils, algorithm, math

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos

proc nextInt(): int = parseInt(nextToken())
proc nextFloat(): float64 = parseFloat(nextToken())

const maxPoints = 16
const maxMasks = 1 shl maxPoints

var bitCountTable: array[maxMasks, uint8]

proc countBits(value: int): int =
  int(bitCountTable[value])

var pointsX: array[maxPoints, float64]
var pointsY: array[maxPoints, float64]
var dist2: array[maxPoints, array[maxPoints, float64]]

var candidateRadius2: seq[float64]
var candidateMask: seq[uint16]
var frontierRadius2: seq[float64]
var frontierMask: seq[uint16]

var coverMasks: array[maxPoints, seq[uint16]]
var failedBudget: array[maxMasks, uint8]
var failedMasks: seq[int]
var masksBySize: array[maxPoints, array[maxPoints + 1, seq[int]]]
var distantMask: array[maxPoints, uint16]

proc buildCandidates(n: int) =
  candidateRadius2.setLen 0
  candidateMask.setLen 0
  for i in 0 ..< n:
    for j in i + 1 ..< n:
      let centerX = (pointsX[i] + pointsX[j]) * 0.5
      let centerY = (pointsY[i] + pointsY[j]) * 0.5
      let radius2 = dist2[i][j] * 0.25
      var mask = 0'u16
      for s in 0 ..< n:
        let dx = pointsX[s] - centerX
        let dy = pointsY[s] - centerY
        if dx * dx + dy * dy <= radius2 * (1.0 + 1e-12) + 1e-9:
          mask = mask or (1'u16 shl s)
      candidateRadius2.add radius2
      candidateMask.add mask
  for i in 0 ..< n:
    for j in i + 1 ..< n:
      for k in j + 1 ..< n:
        let sideIJ = dist2[i][j]
        let sideJK = dist2[j][k]
        let sideIK = dist2[i][k]
        let longest = max(sideIJ, max(sideJK, sideIK))
        if longest >= sideIJ + sideJK + sideIK - longest - 1e-12:
          continue
        let ax = pointsX[i]; let ay = pointsY[i]
        let bx = pointsX[j]; let by = pointsY[j]
        let cx = pointsX[k]; let cy = pointsY[k]
        let determinant = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(determinant) < 1e-12:
          continue
        let lengthA = ax * ax + ay * ay
        let lengthB = bx * bx + by * by
        let lengthC = cx * cx + cy * cy
        let centerX = (lengthA * (by - cy) + lengthB * (cy - ay) + lengthC * (ay - by)) / determinant
        let centerY = (lengthA * (cx - bx) + lengthB * (ax - cx) + lengthC * (bx - ax)) / determinant
        let dx = ax - centerX
        let dy = ay - centerY
        let radius2 = dx * dx + dy * dy
        var mask = 0'u16
        for s in 0 ..< n:
          let sx = pointsX[s] - centerX
          let sy = pointsY[s] - centerY
          if sx * sx + sy * sy <= radius2 * (1.0 + 1e-12) + 1e-9:
            mask = mask or (1'u16 shl s)
        candidateRadius2.add radius2
        candidateMask.add mask

proc buildFrontier(n: int) =
  var order = newSeq[int](candidateRadius2.len)
  for i in 0 ..< order.len: order[i] = i
  order.sort(proc (a, b: int): int =
    if candidateRadius2[a] != candidateRadius2[b]:
      cmp(candidateRadius2[a], candidateRadius2[b])
    else:
      cmp(countBits(int(candidateMask[b])), countBits(int(candidateMask[a]))))
  frontierRadius2.setLen 0
  frontierMask.setLen 0
  for idx in order:
    let mask = candidateMask[idx]
    var dominated = false
    for k in 0 ..< frontierMask.len:
      if (mask and frontierMask[k]) == mask:
        dominated = true
        break
    if not dominated:
      frontierRadius2.add candidateRadius2[idx]
      frontierMask.add mask
  for p in 0 ..< n:
    for s in 0 .. n:
      masksBySize[p][s].setLen 0
  for ci in 0 ..< frontierMask.len:
    let mask = int(frontierMask[ci])
    var bits = mask
    while bits != 0:
      let p = countBits((bits and -bits) - 1)
      masksBySize[p][countBits(mask)].add ci
      bits = bits and (bits - 1)

proc buildDistantMask(n: int, radius2: float64) =
  for p in 0 ..< n:
    var mask = 0'u16
    for q in 0 ..< n:
      if dist2[p][q] > radius2 * 4.0:
        mask = mask or (1'u16 shl q)
    distantMask[p] = mask

proc packingBound(mask: int): int =
  var chosen = 0
  var bits = mask
  while bits != 0:
    let p = countBits((bits and -bits) - 1)
    bits = bits and (bits - 1)
    if (chosen and not int(distantMask[p])) == 0:
      chosen = chosen or (1 shl p)
      inc result

proc coverable(n: int, budget: int, activeCount: int, radius2: float64): bool =
  let fullMask = (1 shl n) - 1
  buildDistantMask(n, radius2)
  if packingBound(fullMask) > budget:
    return false
  var largestDisk = 0
  for p in 0 ..< n:
    coverMasks[p].setLen 0
    for s in countdown(n, 1):
      for ci in masksBySize[p][s]:
        if ci >= activeCount: break
        coverMasks[p].add frontierMask[ci]
    if coverMasks[p].len > 0 and countBits(int(coverMasks[p][0])) > largestDisk:
      largestDisk = countBits(int(coverMasks[p][0]))
    var hasSingle = false
    for disk in coverMasks[p]:
      if int(disk) == (1 shl p):
        hasSingle = true
        break
    if not hasSingle:
      coverMasks[p].add uint16(1 shl p)
  failedMasks.setLen 0
  proc canCover(mask: int, remaining: int): bool =
    if mask == 0:
      return true
    if remaining == 0:
      return false
    let maskCount = countBits(mask)
    if maskCount <= remaining:
      return true
    if (maskCount + largestDisk - 1) div largestDisk > remaining:
      return false
    if int(failedBudget[mask]) >= remaining:
      return false
    if packingBound(mask) > remaining:
      return false
    var p = -1
    var fewest = high(int)
    var bits = mask
    while bits != 0:
      let q = countBits((bits and -bits) - 1)
      bits = bits and (bits - 1)
      if coverMasks[q].len < fewest:
        fewest = coverMasks[q].len
        p = q
    for disk in coverMasks[p]:
      if canCover(mask and not int(disk), remaining - 1):
        return true
    if failedBudget[mask] == 0:
      failedMasks.add mask
    failedBudget[mask] = uint8(remaining)
    false
  result = canCover(fullMask, budget)
  for m in failedMasks:
    failedBudget[m] = 0

proc solveCase(n: int, c: int): float64 =
  if c >= n:
    return 0.0
  for i in 0 ..< n:
    for j in 0 ..< n:
      let dx = pointsX[i] - pointsX[j]
      let dy = pointsY[i] - pointsY[j]
      dist2[i][j] = dx * dx + dy * dy
  buildCandidates(n)
  buildFrontier(n)
  if c == 1:
    var best = Inf
    let fullMask = uint16((1 shl n) - 1)
    for ci in 0 ..< frontierMask.len:
      if frontierMask[ci] == fullMask and frontierRadius2[ci] < best:
        best = frontierRadius2[ci]
    return sqrt(best)
  var lo = 0
  var hi = frontierRadius2.len - 1
  while lo < hi:
    let mid = (lo + hi) div 2
    if coverable(n, c, mid + 1, frontierRadius2[mid]): hi = mid
    else: lo = mid + 1
  sqrt(frontierRadius2[lo])

for mask in 1 ..< maxMasks:
  bitCountTable[mask] = bitCountTable[mask shr 1] + uint8(mask and 1)
let caseCount = nextInt()
var outputBuffer = ""
for _ in 0 ..< caseCount:
  let n = nextInt()
  let c = nextInt()
  for i in 0 ..< n:
    pointsX[i] = nextFloat()
    pointsY[i] = nextFloat()
  outputBuffer.add formatFloat(solveCase(n, c), ffDecimal, 6)
  outputBuffer.add '\n'
stdout.write outputBuffer

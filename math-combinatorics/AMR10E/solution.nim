{.push checks: off.}
{.passC: "-O3".}

const modulus = 1000000007'i64
const modulusU64 = 1000000007'u64
const maxDim = 9
const flushThreshold = 1 shl 18

type Matrix = array[maxDim, array[maxDim, int64]]
type Vector = array[maxDim, int64]

var inputData = newString(1 shl 16)
var inputLen = 0
var scanPos = 0
var outputBuffer = newStringOfCap(flushThreshold + 64)

proc loadInput() =
  while true:
    if inputLen == inputData.len:
      inputData.setLen(inputData.len * 2)
    let gotBytes = stdin.readBuffer(addr inputData[inputLen], inputData.len - inputLen)
    if gotBytes <= 0:
      break
    inputLen += gotBytes

proc readInt64(target: var int64): bool =
  while scanPos < inputLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= inputLen:
    return false
  var negative = false
  if inputData[scanPos] == '-':
    negative = true
    inc scanPos
  var value: int64 = 0'i64
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10'i64 + int64(ord(ch) - ord('0'))
    inc scanPos
  if negative:
    value = -value
  target = value
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendInt64(value: int64) =
  var digits: array[24, char]
  var digitCount = 0
  var current = value
  if current == 0'i64:
    digits[0] = '0'
    digitCount = 1
  else:
    while current > 0'i64:
      digits[digitCount] = char(ord('0') + int(current mod 10'i64))
      inc digitCount
      current = current div 10'i64
  for idx in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[idx])
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc multiplyMatrices(leftMat, rightMat: Matrix, dim: int): Matrix =
  for i in 0..<dim:
    var rowSum: array[maxDim, uint64]
    for k in 0..<dim:
      let leftVal = uint64(leftMat[i][k])
      if leftVal == 0'u64:
        continue
      for j in 0..<dim:
        rowSum[j] += leftVal * uint64(rightMat[k][j])
    for j in 0..<dim:
      result[i][j] = int64(rowSum[j] mod modulusU64)

proc multiplyMatrixVector(mat: Matrix, vec: Vector, dim: int): Vector =
  for i in 0..<dim:
    var cellSum: uint64 = 0'u64
    for j in 0..<dim:
      cellSum += uint64(mat[i][j]) * uint64(vec[j])
    result[i] = int64(cellSum mod modulusU64)

proc matrixPower(baseMat: Matrix, dim: int, exponent: int64): Matrix =
  for i in 0..<dim:
    result[i][i] = 1'i64
  var curBase = baseMat
  var remExp = exponent
  while remExp > 0'i64:
    if (remExp and 1'i64) != 0'i64:
      result = multiplyMatrices(result, curBase, dim)
    remExp = remExp shr 1
    if remExp > 0'i64:
      curBase = multiplyMatrices(curBase, curBase, dim)

proc solveCase(termCount: int64, order: int, step: int,
               seeds: array[8, int64], coeffs: array[8, int64]): int64 =
  var prefixSum: int64 = 0'i64
  let firstBeyond = (int64(order) + int64(step) - 1'i64) div int64(step)
  if termCount < firstBeyond:
    var idx = step
    var taken: int64 = 0'i64
    while taken < termCount:
      prefixSum += seeds[idx - 1]
      if prefixSum >= modulus:
        prefixSum -= modulus
      idx += step
      inc taken
    return prefixSum
  var seedStep = step
  while seedStep < order:
    prefixSum += seeds[seedStep - 1]
    if prefixSum >= modulus:
      prefixSum -= modulus
    seedStep += step
  let startIndex = int(firstBeyond) * step
  var seqVals: array[20, int64]
  for i in 0..<order:
    seqVals[i] = seeds[i]
  for pos in order..<startIndex:
    var acc: uint64 = 0'u64
    for j in 0..<order:
      acc += uint64(coeffs[j]) * uint64(seqVals[pos - 1 - j])
    seqVals[pos] = int64(acc mod modulusU64)
  var companion: Matrix
  for j in 0..<order:
    companion[0][j] = coeffs[j]
  for i in 1..<order:
    companion[i][i - 1] = 1'i64
  let stepMatrix = matrixPower(companion, order, int64(step))
  let augDim = order + 1
  var trans: Matrix
  for i in 0..<order:
    for j in 0..<order:
      trans[i][j] = stepMatrix[i][j]
  trans[order][0] = 1'i64
  trans[order][order] = 1'i64
  var stateVec: Vector
  for i in 0..<order:
    stateVec[i] = seqVals[startIndex - 1 - i]
  stateVec[order] = 0'i64
  var remSteps = termCount - firstBeyond + 1'i64
  while remSteps > 0'i64:
    if (remSteps and 1'i64) != 0'i64:
      stateVec = multiplyMatrixVector(trans, stateVec, augDim)
    remSteps = remSteps shr 1
    if remSteps > 0'i64:
      trans = multiplyMatrices(trans, trans, augDim)
  result = prefixSum + stateVec[order]
  if result >= modulus:
    result -= modulus

proc main() =
  loadInput()
  var caseCount: int64 = 0'i64
  if not readInt64(caseCount):
    return
  for caseIndex in 0..<caseCount:
    var termCount: int64 = 0'i64
    var orderRaw: int64 = 0'i64
    var stepRaw: int64 = 0'i64
    discard readInt64(termCount)
    discard readInt64(orderRaw)
    discard readInt64(stepRaw)
    let order = int(orderRaw)
    let step = int(stepRaw)
    var seeds: array[8, int64]
    var coeffs: array[8, int64]
    for i in 0..<order:
      var seedVal: int64 = 0'i64
      discard readInt64(seedVal)
      seeds[i] = seedVal mod modulus
    for i in 0..<order:
      var coeffVal: int64 = 0'i64
      discard readInt64(coeffVal)
      coeffs[i] = coeffVal mod modulus
    appendInt64(solveCase(termCount, order, step, seeds, coeffs))
  flushOutput()

main()

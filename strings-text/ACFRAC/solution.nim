{.push checks: off.}
{.passC: "-O3".}

const readBlockBytes = 1 shl 16
const flushBlockBytes = 1 shl 17
const limbBase: int64 = 1000000000
const limbDigits = 9

proc readBulkStdin(): string =
  result = ""
  var totalBytes = 0
  while true:
    result.setLen(totalBytes + readBlockBytes)
    let gotBytes = stdin.readBuffer(addr result[totalBytes], readBlockBytes)
    if gotBytes <= 0:
      result.setLen(totalBytes)
      break
    totalBytes += gotBytes

proc nextTokenSpan(data: string, pos: var int, tokenStart: var int, tokenLen: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  tokenStart = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  tokenLen = pos - tokenStart

proc isCaseCommand(data: string, tokenStart: int, tokenLen: int): bool =
  if tokenLen != 1:
    return false
  let ch = data[tokenStart]
  return ch == 'A' or ch == 'B' or ch == 'C'

var outputBuffer = newStringOfCap(flushBlockBytes + 1024)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendText(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendChar(character: char) =
  outputBuffer.add character
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendRepeatedChar(character: char, count: int) =
  var remaining = count
  while remaining > 0:
    var chunk = remaining
    if chunk > flushBlockBytes:
      chunk = flushBlockBytes
    let oldLen = outputBuffer.len
    outputBuffer.setLen(oldLen + chunk)
    for index in oldLen .. oldLen + chunk - 1:
      outputBuffer[index] = character
    remaining -= chunk
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()

proc trimBigInt(limbs: var seq[int32]) =
  var newLen = limbs.len
  while newLen > 0 and limbs[newLen - 1] == 0:
    newLen -= 1
  if newLen != limbs.len:
    limbs.setLen(newLen)

proc oneBigInt(): seq[int32] =
  result = newSeq[int32](1)
  result[0] = 1

proc isOne(limbs: seq[int32]): bool =
  return limbs.len == 1 and limbs[0] == 1

proc compareBigInt(left: seq[int32], right: seq[int32]): int =
  if left.len != right.len:
    if left.len < right.len:
      return -1
    return 1
  var idx = left.len - 1
  while idx >= 0:
    if left[idx] != right[idx]:
      if left[idx] < right[idx]:
        return -1
      return 1
    idx -= 1
  return 0

proc parseFirstBigInt(data: string, spanStart: int, spanLen: int): seq[int32] =
  let spanStop = spanStart + spanLen
  var firstDigit = spanStart
  while firstDigit < spanStop and (data[firstDigit] < '0' or data[firstDigit] > '9'):
    firstDigit += 1
  var pastDigits = firstDigit
  while pastDigits < spanStop and data[pastDigits] >= '0' and data[pastDigits] <= '9':
    pastDigits += 1
  while firstDigit < pastDigits and data[firstDigit] == '0':
    firstDigit += 1
  if firstDigit >= pastDigits:
    return newSeq[int32](0)
  let digitTotal = pastDigits - firstDigit
  let limbCount = (digitTotal + limbDigits - 1) div limbDigits
  result = newSeq[int32](limbCount)
  var cursor = pastDigits
  var limbIndex = 0
  while cursor > firstDigit:
    var chunkStart = cursor - limbDigits
    if chunkStart < firstDigit:
      chunkStart = firstDigit
    var limbValue: int32 = 0
    for pos in chunkStart .. cursor - 1:
      limbValue = limbValue * 10 + int32(int(data[pos]) - 48)
    result[limbIndex] = limbValue
    limbIndex += 1
    cursor = chunkStart
  trimBigInt(result)

proc bigIntToString(limbs: seq[int32]): string =
  if limbs.len == 0:
    return "0"
  let topText = $limbs[limbs.len - 1]
  let totalChars = topText.len + (limbs.len - 1) * limbDigits
  result = newString(totalChars)
  var writePos = 0
  for idx in 0 .. topText.len - 1:
    result[writePos] = topText[idx]
    writePos += 1
  var limbIndex = limbs.len - 2
  while limbIndex >= 0:
    var limbValue = int(limbs[limbIndex])
    var offset = limbDigits - 1
    while offset >= 0:
      result[writePos + offset] = char(48 + (limbValue mod 10))
      limbValue = limbValue div 10
      offset -= 1
    writePos += limbDigits
    limbIndex -= 1

proc addBigInt(left: seq[int32], right: seq[int32]): seq[int32] =
  var maxLen = left.len
  if right.len > maxLen:
    maxLen = right.len
  result = newSeq[int32](maxLen + 1)
  var carry: int64 = 0
  for idx in 0 .. maxLen - 1:
    var sum = carry
    if idx < left.len:
      sum += int64(left[idx])
    if idx < right.len:
      sum += int64(right[idx])
    if sum >= limbBase:
      result[idx] = int32(sum - limbBase)
      carry = 1
    else:
      result[idx] = int32(sum)
      carry = 0
  result[maxLen] = int32(carry)
  trimBigInt(result)

proc subBigInt(left: seq[int32], right: seq[int32]): seq[int32] =
  if compareBigInt(left, right) <= 0:
    return newSeq[int32](0)
  result = newSeq[int32](left.len)
  var borrow: int64 = 0
  for idx in 0 .. left.len - 1:
    var diff = int64(left[idx]) - borrow
    if idx < right.len:
      diff -= int64(right[idx])
    if diff < 0:
      diff += limbBase
      borrow = 1
    else:
      borrow = 0
    result[idx] = int32(diff)
  trimBigInt(result)

proc mulLimbBigInt(left: seq[int32], factor: int64): seq[int32] =
  if left.len == 0 or factor <= 0:
    return newSeq[int32](0)
  result = newSeq[int32](left.len + 1)
  var carry: int64 = 0
  for idx in 0 .. left.len - 1:
    let product = int64(left[idx]) * factor + carry
    result[idx] = int32(product mod limbBase)
    carry = product div limbBase
  result[left.len] = int32(carry)
  trimBigInt(result)

proc mulBigInt(left: seq[int32], right: seq[int32]): seq[int32] =
  if left.len == 0 or right.len == 0:
    return newSeq[int32](0)
  if right.len == 1:
    return mulLimbBigInt(left, int64(right[0]))
  if left.len == 1:
    return mulLimbBigInt(right, int64(left[0]))
  result = newSeq[int32](left.len + right.len)
  for leftIdx in 0 .. left.len - 1:
    let leftLimb = int64(left[leftIdx])
    var carry: int64 = 0
    for rightIdx in 0 .. right.len - 1:
      let total = int64(result[leftIdx + rightIdx]) + leftLimb * int64(right[rightIdx]) + carry
      result[leftIdx + rightIdx] = int32(total mod limbBase)
      carry = total div limbBase
    var carryPos = leftIdx + right.len
    while carry > 0:
      let sum = int64(result[carryPos]) + carry
      result[carryPos] = int32(sum mod limbBase)
      carry = sum div limbBase
      carryPos += 1
  trimBigInt(result)

proc divModBigInt(dividend: seq[int32], divisor: seq[int32]): tuple[quotient: seq[int32], remainder: seq[int32]] =
  if divisor.len == 0:
    return (newSeq[int32](0), newSeq[int32](0))
  let cmp = compareBigInt(dividend, divisor)
  if cmp < 0:
    return (newSeq[int32](0), dividend)
  if cmp == 0:
    return (oneBigInt(), newSeq[int32](0))
  if divisor.len == 1:
    let divLimb = int64(divisor[0])
    var quotient = newSeq[int32](dividend.len)
    var remValue: int64 = 0
    var idx = dividend.len - 1
    while idx >= 0:
      let current = remValue * limbBase + int64(dividend[idx])
      quotient[idx] = int32(current div divLimb)
      remValue = current mod divLimb
      idx -= 1
    trimBigInt(quotient)
    var remainder = newSeq[int32](0)
    if remValue > 0:
      remainder.add(int32(remValue))
    return (quotient, remainder)
  let divLen = divisor.len
  let topDiv = int64(divisor[divLen - 1])
  var quotient = newSeq[int32](dividend.len)
  var remainder = newSeq[int32](0)
  var idx = dividend.len - 1
  while idx >= 0:
    if remainder.len > 0 or dividend[idx] != 0:
      let oldLen = remainder.len
      remainder.setLen(oldLen + 1)
      var shiftIdx = oldLen
      while shiftIdx >= 1:
        remainder[shiftIdx] = remainder[shiftIdx - 1]
        shiftIdx -= 1
      remainder[0] = dividend[idx]
    if compareBigInt(remainder, divisor) >= 0:
      var topRem = int64(remainder[divLen - 1])
      if remainder.len > divLen:
        topRem += int64(remainder[divLen]) * limbBase
      var lowDigit = topRem div (topDiv + 1)
      if lowDigit < 1:
        lowDigit = 1
      var highDigit = (topRem + 1) div topDiv
      if highDigit >= limbBase:
        highDigit = limbBase - 1
      var bestDigit = lowDigit
      while lowDigit <= highDigit:
        let midDigit = (lowDigit + highDigit) div 2
        let candidate = mulLimbBigInt(divisor, midDigit)
        if compareBigInt(candidate, remainder) <= 0:
          bestDigit = midDigit
          lowDigit = midDigit + 1
        else:
          highDigit = midDigit - 1
      quotient[idx] = int32(bestDigit)
      remainder = subBigInt(remainder, mulLimbBigInt(divisor, bestDigit))
    idx -= 1
  trimBigInt(quotient)
  return (quotient, remainder)

proc greatestDivisor(first: seq[int32], second: seq[int32]): seq[int32] =
  var left = first
  var right = second
  while right.len > 0:
    let step = divModBigInt(left, right)
    left = right
    right = step.remainder
  return left

proc continuedTerms(numeratorIn: seq[int32], denominatorIn: seq[int32]): seq[string] =
  result = newSeq[string](0)
  if denominatorIn.len == 0:
    return result
  let divisor = greatestDivisor(numeratorIn, denominatorIn)
  var numerator = divModBigInt(numeratorIn, divisor).quotient
  var denominator = divModBigInt(denominatorIn, divisor).quotient
  while denominator.len > 0 and not isOne(denominator):
    let step = divModBigInt(numerator, denominator)
    result.add(bigIntToString(step.quotient))
    numerator = denominator
    denominator = step.remainder
  let lastTerm = subBigInt(numerator, oneBigInt())
  result.add(bigIntToString(lastTerm))

proc writeFractionPicture(numerator: seq[int32], denominator: seq[int32]) =
  let termTexts = continuedTerms(numerator, denominator)
  if termTexts.len == 0:
    return
  var pictureWidth = 3 * termTexts.len + 1
  for termIdx in 0 .. termTexts.len - 1:
    pictureWidth += termTexts[termIdx].len
  var column = 0
  for termIdx in 0 .. termTexts.len - 1:
    let digits = termTexts[termIdx]
    let nextColumn = column + digits.len + 3
    let markerColumn = (nextColumn + pictureWidth - 1) div 2
    appendRepeatedChar('.', markerColumn)
    appendChar('1')
    appendRepeatedChar('.', pictureWidth - 1 - markerColumn)
    appendChar('\n')
    appendRepeatedChar('.', column)
    appendText(digits)
    appendText(".+.")
    appendRepeatedChar('-', pictureWidth - nextColumn)
    appendChar('\n')
    column = nextColumn
  appendRepeatedChar('.', pictureWidth - 1)
  appendChar('1')
  appendChar('\n')

proc restoreFraction(coefficients: seq[seq[int32]]): tuple[numerator: seq[int32], denominator: seq[int32]] =
  var numerator = oneBigInt()
  var denominator = oneBigInt()
  var termIdx = coefficients.len - 1
  while termIdx >= 0:
    let nextNumerator = addBigInt(denominator, mulBigInt(coefficients[termIdx], numerator))
    denominator = numerator
    numerator = nextNumerator
    termIdx -= 1
  return (numerator, denominator)

let inputData = readBulkStdin()
var scanPos = 0
var tokenStart = 0
var tokenLen = 0
nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)
var caseNumber = 0

while tokenLen > 0:
  let currentKind = inputData[tokenStart]
  if tokenLen == 1 and currentKind == 'C':
    break
  if tokenLen == 1 and currentKind == 'A':
    var numStart = 0
    var numLen = 0
    nextTokenSpan(inputData, scanPos, numStart, numLen)
    if numLen == 0:
      break
    var denStart = 0
    var denLen = 0
    nextTokenSpan(inputData, scanPos, denStart, denLen)
    if denLen == 0:
      break
    caseNumber += 1
    appendText("Case ")
    appendText($caseNumber)
    appendText(":\n")
    let numerator = parseFirstBigInt(inputData, numStart, numLen)
    let denominator = parseFirstBigInt(inputData, denStart, denLen)
    writeFractionPicture(numerator, denominator)
    nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)
  elif tokenLen == 1 and currentKind == 'B':
    var coefficients = newSeq[seq[int32]](0)
    var artLineIndex = 0
    while true:
      nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)
      if tokenLen == 0 or isCaseCommand(inputData, tokenStart, tokenLen):
        break
      if artLineIndex mod 2 == 1:
        coefficients.add(parseFirstBigInt(inputData, tokenStart, tokenLen))
      artLineIndex += 1
    caseNumber += 1
    appendText("Case ")
    appendText($caseNumber)
    appendText(":\n")
    let restored = restoreFraction(coefficients)
    appendText(bigIntToString(restored.numerator))
    appendChar(' ')
    appendText(bigIntToString(restored.denominator))
    appendChar('\n')
  else:
    nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)

flushOutput()

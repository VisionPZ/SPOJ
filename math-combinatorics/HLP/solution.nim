{.push checks: off.}
{.passC: "-O3".}

const decimalBase = 1_000_000_000'u64
const maxArrangementLength = 300

type BigInt = seq[uint32]

proc normalize(value: var BigInt) =
  while value.len > 1 and value[value.len - 1] == 0:
    value.setLen value.len - 1

proc addBig(left, right: BigInt): BigInt =
  let length = max(left.len, right.len)
  result = newSeq[uint32](length + 1)
  var carry: uint64 = 0
  for index in 0..<length:
    var total = carry
    if index < left.len: total += uint64(left[index])
    if index < right.len: total += uint64(right[index])
    result[index] = uint32(total mod decimalBase)
    carry = total div decimalBase
  result[length] = uint32(carry)
  normalize(result)

proc subBig(left, right: BigInt): BigInt =
  result = newSeq[uint32](left.len)
  var borrow: int64 = 0
  for index in 0..<left.len:
    var difference = int64(left[index]) - borrow
    if index < right.len: difference -= int64(right[index])
    if difference < 0:
      difference += int64(decimalBase)
      borrow = 1
    else:
      borrow = 0
    result[index] = uint32(difference)
  normalize(result)

proc mulSmall(value: BigInt, factor: uint32): BigInt =
  if factor == 0'u32:
    return @[0'u32]
  result = newSeq[uint32](value.len + 1)
  var carry: uint64 = 0
  for index in 0..<value.len:
    let product = uint64(value[index]) * uint64(factor) + carry
    result[index] = uint32(product mod decimalBase)
    carry = product div decimalBase
  result[value.len] = uint32(carry)
  normalize(result)

proc mulAddSmall(value: var BigInt, factor, term: uint32) =
  var carry = uint64(term)
  for index in 0..<value.len:
    let product = uint64(value[index]) * uint64(factor) + carry
    value[index] = uint32(product mod decimalBase)
    carry = product div decimalBase
  while carry > 0'u64:
    value.add uint32(carry mod decimalBase)
    carry = carry div decimalBase

proc compareBig(left, right: BigInt): int =
  if left.len != right.len:
    return (if left.len < right.len: -1 else: 1)
  for index in countdown(left.len - 1, 0):
    if left[index] != right[index]:
      return (if left[index] < right[index]: -1 else: 1)
  return 0

proc fromDecimal(text: string, startPos, endPos: int): BigInt =
  result = @[0'u32]
  var index = startPos
  while index < endPos:
    let chunkEnd = min(index + 9, endPos)
    var chunk: uint32 = 0
    var factor: uint32 = 1
    for position in index..<chunkEnd:
      chunk = chunk * 10 + uint32(ord(text[position]) - ord('0'))
      factor *= 10
    result.mulAddSmall(factor, chunk)
    index = chunkEnd
  normalize(result)

var arrangements: array[maxArrangementLength + 1, BigInt]
arrangements[0] = @[1'u32]
arrangements[1] = @[1'u32]
arrangements[2] = @[0'u32]
arrangements[3] = @[0'u32]
arrangements[4] = @[2'u32]
for length in 5..maxArrangementLength:
  let positive = addBig(mulSmall(arrangements[length - 1], uint32(length + 1)),
                        mulSmall(arrangements[length - 4], uint32(length - 3)))
  let negative = addBig(mulSmall(arrangements[length - 2], uint32(length - 2)),
                        mulSmall(arrangements[length - 3], uint32(length - 5)))
  arrangements[length] = subBig(positive, negative)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var outputBuffer = ""
var scanPos = 0
while scanPos < inputData.len:
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  let numberStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    scanPos += 1
  let competitorCount = fromDecimal(inputData, numberStart, scanPos)
  var required = @[0'u32]
  if compareBig(competitorCount, @[2'u32]) >= 0:
    required = competitorCount
    if competitorCount[0] mod 2 == 0:
      required = subBig(competitorCount, @[1'u32])
  var answer = 1
  while answer < maxArrangementLength and compareBig(arrangements[answer], required) < 0:
    answer += 1
  outputBuffer.add $answer
  outputBuffer.add '\n'

stdout.write outputBuffer

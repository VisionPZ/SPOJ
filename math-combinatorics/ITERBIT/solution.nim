{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const modulus = 1000000007

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc nextDigits(): string =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    result.add inputData[scanPos]
    inc scanPos

proc toLimbs(numberText: string): seq[uint32] =
  result = @[0'u32]
  for character in numberText:
    var carry = uint64(int(character) - 48)
    for limbIndex in 0..<result.len:
      let current = uint64(result[limbIndex]) * 10 + carry
      result[limbIndex] = uint32(current and 0xffffffff'u64)
      carry = current shr 32
    while carry > 0'u64:
      result.add uint32(carry and 0xffffffff'u64)
      carry = carry shr 32

proc bitLength(limbs: seq[uint32]): int =
  if limbs.len == 0 or limbs[^1] == 0'u32:
    return 0
  result = (limbs.len - 1) * 32
  var top = limbs[^1]
  while top > 0'u32:
    inc result
    top = top shr 1

proc bitAt(limbs: seq[uint32], position: int): int =
  int((limbs[position div 32] shr (position mod 32)) and 1'u32)

let caseCount = nextInt()
var caseLimbs = newSeq[seq[uint32]](caseCount)
var caseBits = newSeq[int](caseCount)
var caseK = newSeq[int](caseCount)
var maxBits = 0
for index in 0..<caseCount:
  let numberText = nextDigits()
  caseK[index] = nextInt()
  caseLimbs[index] = toLimbs(numberText)
  caseBits[index] = bitLength(caseLimbs[index])
  if caseBits[index] > maxBits:
    maxBits = caseBits[index]

var popSmall = newSeq[int](maxBits + 2)
for value in 1..(maxBits + 1):
  popSmall[value] = popSmall[value shr 1] + (value and 1)

var reach = newSeq[int](maxBits + 2)
for value in 1..(maxBits + 1):
  if value == 1:
    reach[value] = 1
  else:
    reach[value] = 1 + reach[popSmall[value]]

let rowSize = maxBits + 2
var answers = newSeq[int](caseCount)

var kValues: seq[int] = @[]
for index in 0..<caseCount:
  if caseK[index] notin kValues:
    kValues.add caseK[index]

for targetK in kValues:
  var reachable = false
  for value in 0..maxBits:
    if reach[value] == targetK:
      reachable = true
  if not reachable:
    continue
  var rows = newSeq[seq[int]](maxBits + 1)
  var currentRow = newSeq[int](rowSize)
  for value in 0..maxBits:
    if reach[value] == targetK:
      currentRow[value] = 1
  rows[0] = currentRow
  for step in 1..maxBits:
    var nextRow = newSeq[int](rowSize)
    for value in 0..maxBits:
      nextRow[value] = (currentRow[value] + currentRow[value + 1]) mod modulus
    rows[step] = nextRow
    currentRow = nextRow
  for index in 0..<caseCount:
    if caseK[index] != targetK:
      continue
    var onesAbove = 0
    var total = 0
    if caseBits[index] > 0:
      for position in countdown(caseBits[index] - 1, 0):
        if bitAt(caseLimbs[index], position) == 1:
          total += rows[position][onesAbove]
          inc onesAbove
    total += rows[0][onesAbove]
    answers[index] = total mod modulus

var outputBuffer = ""
for index in 0..<caseCount:
  outputBuffer.add $answers[index]
  outputBuffer.add '\n'
stdout.write outputBuffer

{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const maxSigDigits = 18
const maxExponentLimit = 1000000000
const maxRatioExpDiff = 290
const insertionThreshold = 48
const radixBits = 8
const radixBuckets = 1 shl radixBits
const radixMask = (1'u64 shl radixBits) - 1'u64
const signBitMask = 0x8000000000000000'u64
const minSortKey = 0'u64
const upperCaperTag = 0'u8
const lowerCaperTag = 1'u8
const upperPepperTag = 2'u8
const lowerPepperTag = 3'u8

const pow10Small: array[0..17, float64] = [
  1.0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9,
  1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17
]

type
  ScaledFloat = object
    mantissaValue: float64
    exp10: int

  RayEntry = object
    sortKey: uint64
    tag: uint8

proc readAllStdin(): string =
  var buffer = newStringOfCap(readChunkBytes)
  var chunk: array[readChunkBytes, char]
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLen = buffer.len
    buffer.setLen(oldLen + bytesRead)
    copyMem(addr buffer[oldLen], addr chunk[0], bytesRead)
  result = buffer

proc skipWhitespace(inputData: string, scanPos: var int, inputLen: int) {.inline.} =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos

proc nextInt(inputData: string, scanPos: var int, inputLen: int, hasValue: var bool): int =
  skipWhitespace(inputData, scanPos, inputLen)
  if scanPos >= inputLen:
    hasValue = false
    return 0
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var value = 0
  while scanPos < inputLen:
    let digit = int(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  hasValue = true
  if isNegative:
    result = -value
  else:
    result = value

proc nextScaledFloat(inputData: string, scanPos: var int, inputLen: int): ScaledFloat =
  skipWhitespace(inputData, scanPos, inputLen)
  var isNegative = false
  if scanPos < inputLen:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var mantissa = 0'i64
  var sigDigits = 0
  var extraExp = 0
  while scanPos < inputLen:
    let digit = int(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    if sigDigits == 0 and digit == 0:
      inc scanPos
      continue
    if sigDigits < maxSigDigits:
      mantissa = mantissa * 10'i64 + int64(digit)
      inc sigDigits
    else:
      inc extraExp
    inc scanPos
  if scanPos < inputLen and inputData[scanPos] == '.':
    inc scanPos
    while scanPos < inputLen:
      let digit = int(inputData[scanPos]) - firstDigitCode
      if digit < 0 or digit > 9:
        break
      if sigDigits == 0 and digit == 0:
        dec extraExp
      elif sigDigits < maxSigDigits:
        mantissa = mantissa * 10'i64 + int64(digit)
        inc sigDigits
        dec extraExp
      inc scanPos
  if scanPos < inputLen and (inputData[scanPos] == 'e' or inputData[scanPos] == 'E'):
    inc scanPos
    var expNegative = false
    if scanPos < inputLen:
      if inputData[scanPos] == '-':
        expNegative = true
        inc scanPos
      elif inputData[scanPos] == '+':
        inc scanPos
    var expValue = 0
    while scanPos < inputLen:
      let digit = int(inputData[scanPos]) - firstDigitCode
      if digit < 0 or digit > 9:
        break
      if expValue < maxExponentLimit:
        expValue = expValue * 10 + digit
      inc scanPos
    if expNegative:
      extraExp = extraExp - expValue
    else:
      extraExp = extraExp + expValue
  if mantissa == 0'i64:
    return ScaledFloat(mantissaValue: 0.0, exp10: 0)
  var value = float64(mantissa) / pow10Small[sigDigits - 1]
  if isNegative:
    value = -value
  result = ScaledFloat(mantissaValue: value, exp10: extraExp + (sigDigits - 1))

proc scaleByPow10(value: float64, exponent: int): float64 {.inline.} =
  if exponent == 0:
    return value
  var clampedExp = exponent
  if clampedExp > maxRatioExpDiff:
    clampedExp = maxRatioExpDiff
  elif clampedExp < -maxRatioExpDiff:
    clampedExp = -maxRatioExpDiff
  var factor = 1.0
  var base = 10.0
  var remaining = if clampedExp < 0: -clampedExp else: clampedExp
  while remaining > 0:
    if (remaining and 1) != 0:
      factor = factor * base
    remaining = remaining shr 1
    if remaining > 0:
      base = base * base
  if clampedExp < 0:
    result = value / factor
  else:
    result = value * factor

proc floatToSortKey(value: float64): uint64 {.inline.} =
  var cleanValue = value
  if cleanValue == 0.0:
    cleanValue = 0.0
  let bits = cast[uint64](cleanValue)
  if (bits and signBitMask) != 0'u64:
    result = not bits
  else:
    result = bits xor signBitMask

proc makeEntry(xCoord: ScaledFloat, yCoord: ScaledFloat, isCaper: bool, inUpper: var bool): RayEntry {.inline.} =
  let xZero = xCoord.mantissaValue == 0.0
  let yZero = yCoord.mantissaValue == 0.0
  var xVal = xCoord.mantissaValue
  var yVal = yCoord.mantissaValue
  inUpper = (yVal > 0.0) or (yZero and xVal > 0.0)
  if not inUpper:
    xVal = -xVal
    yVal = -yVal
  var key: uint64
  if yZero:
    key = minSortKey
  elif xZero:
    key = floatToSortKey(0.0)
  else:
    let slope = scaleByPow10(-xVal / yVal, xCoord.exp10 - yCoord.exp10)
    key = floatToSortKey(slope)
  var entryTag: uint8
  if isCaper:
    if inUpper:
      entryTag = upperCaperTag
    else:
      entryTag = lowerCaperTag
  else:
    if inUpper:
      entryTag = upperPepperTag
    else:
      entryTag = lowerPepperTag
  result = RayEntry(sortKey: key, tag: entryTag)

proc insertionSortEntries(entries: var seq[RayEntry], count: int) =
  for idx in 1 ..< count:
    let current = entries[idx]
    var movePos = idx - 1
    while movePos >= 0 and entries[movePos].sortKey > current.sortKey:
      entries[movePos + 1] = entries[movePos]
      dec movePos
    entries[movePos + 1] = current

proc sortEntries(entries: var seq[RayEntry], scratch: var seq[RayEntry], count: int): bool =
  if count <= insertionThreshold:
    insertionSortEntries(entries, count)
    return false
  var counts: array[radixBuckets, int]
  var inScratch = false
  var shift = 0
  while shift < 64:
    for bucket in 0 ..< radixBuckets:
      counts[bucket] = 0
    if not inScratch:
      for idx in 0 ..< count:
        inc counts[int((entries[idx].sortKey shr shift) and radixMask)]
      let firstBucket = int((entries[0].sortKey shr shift) and radixMask)
      if counts[firstBucket] != count:
        var runningSum = 0
        for bucket in 0 ..< radixBuckets:
          let bucketCount = counts[bucket]
          counts[bucket] = runningSum
          runningSum = runningSum + bucketCount
        for idx in 0 ..< count:
          let item = entries[idx]
          let bucket = int((item.sortKey shr shift) and radixMask)
          let destPos = counts[bucket]
          scratch[destPos] = item
          counts[bucket] = destPos + 1
        inScratch = true
    else:
      for idx in 0 ..< count:
        inc counts[int((scratch[idx].sortKey shr shift) and radixMask)]
      let firstBucket = int((scratch[0].sortKey shr shift) and radixMask)
      if counts[firstBucket] != count:
        var runningSum = 0
        for bucket in 0 ..< radixBuckets:
          let bucketCount = counts[bucket]
          counts[bucket] = runningSum
          runningSum = runningSum + bucketCount
        for idx in 0 ..< count:
          let item = scratch[idx]
          let bucket = int((item.sortKey shr shift) and radixMask)
          let destPos = counts[bucket]
          entries[destPos] = item
          counts[bucket] = destPos + 1
        inScratch = false
    shift = shift + radixBits
  result = inScratch

proc canSplitPizza(entries: seq[RayEntry], count: int, neededCapers: int, neededPeppers: int, startCapers: int, startPeppers: int): bool =
  var capersIn = startCapers
  var peppersIn = startPeppers
  if capersIn == neededCapers and peppersIn == neededPeppers:
    return true
  for idx in 0 ..< count:
    let entryTag = entries[idx].tag
    if entryTag == upperCaperTag:
      dec capersIn
    elif entryTag == lowerCaperTag:
      inc capersIn
    elif entryTag == upperPepperTag:
      dec peppersIn
    else:
      inc peppersIn
    if capersIn == neededCapers and peppersIn == neededPeppers:
      return true
  result = false

proc run() =
  let inputData = readAllStdin()
  let inputLen = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var entries = newSeq[RayEntry](0)
  var scratch = newSeq[RayEntry](0)
  while true:
    var hasValue = false
    let capersCount = nextInt(inputData, scanPos, inputLen, hasValue)
    if not hasValue:
      break
    let peppersCount = nextInt(inputData, scanPos, inputLen, hasValue)
    if not hasValue or capersCount < 0 or peppersCount < 0:
      break
    let totalCount = capersCount + peppersCount
    if entries.len < totalCount:
      entries.setLen(totalCount)
      scratch.setLen(totalCount)
    var capersIn = 0
    var peppersIn = 0
    var inUpper = false
    for idx in 0 ..< capersCount:
      let xCoord = nextScaledFloat(inputData, scanPos, inputLen)
      let yCoord = nextScaledFloat(inputData, scanPos, inputLen)
      entries[idx] = makeEntry(xCoord, yCoord, true, inUpper)
      if inUpper:
        inc capersIn
    for idx in 0 ..< peppersCount:
      let xCoord = nextScaledFloat(inputData, scanPos, inputLen)
      let yCoord = nextScaledFloat(inputData, scanPos, inputLen)
      entries[capersCount + idx] = makeEntry(xCoord, yCoord, false, inUpper)
      if inUpper:
        inc peppersIn
    let inScratch = sortEntries(entries, scratch, totalCount)
    let neededCapers = capersCount div 2
    let neededPeppers = peppersCount div 2
    let possible = if inScratch:
      canSplitPizza(scratch, totalCount, neededCapers, neededPeppers, capersIn, peppersIn)
    else:
      canSplitPizza(entries, totalCount, neededCapers, neededPeppers, capersIn, peppersIn)
    if possible:
      outputBuffer.add("YES\n")
    else:
      outputBuffer.add("NO\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

run()

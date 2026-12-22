{.push checks: off.}
{.passC: "-O3".}

const
  MaxStoneLimit = 70
  DirectModLimit = 1 shl 18
  RadixMask = 1023
  ThirdPassThreshold = 1 shl 20
  OutputChunkSize = 1 shl 18

proc readAllInput(): string =
  result = newString(4096)
  var totalBytes = 0
  while true:
    if result.len - totalBytes == 0:
      result.setLen(result.len shl 1)
    let gotBytes = stdin.readBuffer(addr result[totalBytes], result.len - totalBytes)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
  result.setLen(totalBytes)

var
  inputData = ""
  scanPos = 0
  outputBuffer = newString(OutputChunkSize)
  outputLength = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  result = value

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendIntLine(number: int) =
  if outputLength + 24 > OutputChunkSize:
    flushOutput()
  var digits: array[0..23, char]
  var digitCount = 0
  var remaining = number
  if remaining == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      digits[digitCount] = chr(ord('0') + (remaining mod 10))
      remaining = remaining div 10
      inc digitCount
  for i in countdown(digitCount - 1, 0):
    outputBuffer[outputLength] = digits[i]
    inc outputLength
  outputBuffer[outputLength] = '\n'
  inc outputLength

proc buildPrimes(limit: int): seq[int] =
  result = @[]
  for candidate in 2 .. limit:
    var isPrime = true
    var divisor = 2
    while divisor * divisor <= candidate:
      if candidate mod divisor == 0:
        isPrime = false
        break
      inc divisor
    if isPrime:
      result.add(candidate)

proc prefixSumBuckets(counts: var array[0..RadixMask, int32]) =
  var runningTotal: int32 = 0
  for i in 0 .. RadixMask:
    let saved = counts[i]
    counts[i] = runningTotal
    runningTotal += saved

proc main() =
  inputData = readAllInput()
  if inputData.len == 0:
    return
  let testCount = nextInt()
  if testCount <= 0:
    return

  var queryStones = newSeq[int](testCount)
  var queryModuli = newSeq[int](testCount)
  var maxStones = 0
  var maxDirectMod = 0
  var needRadix = false
  for i in 0 ..< testCount:
    let stoneCount = nextInt()
    let modulus = nextInt()
    queryStones[i] = stoneCount
    queryModuli[i] = modulus
    if stoneCount > maxStones:
      maxStones = stoneCount
    if modulus <= DirectModLimit:
      if modulus > maxDirectMod:
        maxDirectMod = modulus
    else:
      needRadix = true

  let primes = buildPrimes(maxStones)
  var countBySum: array[0..MaxStoneLimit, int]
  countBySum[0] = 1
  for prime in primes:
    for sumIndex in prime .. maxStones:
      countBySum[sumIndex] += countBySum[sumIndex - prime]

  var sumStart: array[0..MaxStoneLimit, int]
  var sumEnd: array[0..MaxStoneLimit, int]
  var cursor: array[0..MaxStoneLimit, int]
  var totalProducts = 0
  for sumIndex in 0 .. maxStones:
    sumStart[sumIndex] = totalProducts
    cursor[sumIndex] = totalProducts
    totalProducts += countBySum[sumIndex]
    sumEnd[sumIndex] = totalProducts

  var products = newSeq[int64](totalProducts)
  products[0] = 1'i64
  cursor[0] = 1
  for prime in primes:
    for sumIndex in countdown(maxStones, prime):
      var factor: int64 = prime
      var cost = prime
      var writeIndex = cursor[sumIndex]
      while cost <= sumIndex:
        let prevSum = sumIndex - cost
        let prevStart = sumStart[prevSum]
        let prevEnd = cursor[prevSum]
        for readIndex in prevStart ..< prevEnd:
          products[writeIndex] = products[readIndex] * factor
          inc writeIndex
        factor *= prime
        cost += prime
      cursor[sumIndex] = writeIndex

  var maxProdPrefix: array[0..MaxStoneLimit, int64]
  var runningMax: int64 = 1
  for sumIndex in 0 .. maxStones:
    for readIndex in sumStart[sumIndex] ..< sumEnd[sumIndex]:
      if products[readIndex] > runningMax:
        runningMax = products[readIndex]
    maxProdPrefix[sumIndex] = runningMax

  var seenStamp: seq[int32]
  if maxDirectMod > 0:
    seenStamp = newSeq[int32](maxDirectMod)
  var currentStamp: int32 = 0

  var workA: seq[int32]
  var workB: seq[int32]
  if needRadix:
    workA = newSeq[int32](totalProducts)
    workB = newSeq[int32](totalProducts)

  var count0: array[0..RadixMask, int32]
  var count1: array[0..RadixMask, int32]
  var count2: array[0..RadixMask, int32]

  for queryIndex in 0 ..< testCount:
    let stoneCount = queryStones[queryIndex]
    let modulus = queryModuli[queryIndex]
    let modulus64 = int64(modulus)
    let itemCount = sumEnd[stoneCount]

    if modulus <= DirectModLimit:
      inc currentStamp
      var distinctCount = 0
      for i in 0 ..< itemCount:
        let prod = products[i]
        let remainder = if prod < modulus64: int32(prod) else: int32(prod mod modulus64)
        if seenStamp[remainder] != currentStamp:
          seenStamp[remainder] = currentStamp
          inc distinctCount
          if distinctCount == modulus:
            break
      appendIntLine(distinctCount)
    elif maxProdPrefix[stoneCount] < modulus64:
      appendIntLine(itemCount)
    else:
      let needThirdPass = modulus > ThirdPassThreshold
      for j in 0 .. RadixMask:
        count0[j] = 0
        count1[j] = 0
      if needThirdPass:
        for j in 0 .. RadixMask:
          count2[j] = 0

      for i in 0 ..< itemCount:
        let prod = products[i]
        let remainder = if prod < modulus64: int32(prod) else: int32(prod mod modulus64)
        workA[i] = remainder
        inc count0[remainder and RadixMask]
        inc count1[(remainder shr 10) and RadixMask]
        if needThirdPass:
          inc count2[(remainder shr 20) and RadixMask]

      prefixSumBuckets(count0)
      for i in 0 ..< itemCount:
        let value = workA[i]
        let bucket = value and RadixMask
        let pos = count0[bucket]
        workB[pos] = value
        count0[bucket] = pos + 1

      prefixSumBuckets(count1)
      for i in 0 ..< itemCount:
        let value = workB[i]
        let bucket = (value shr 10) and RadixMask
        let pos = count1[bucket]
        workA[pos] = value
        count1[bucket] = pos + 1

      var distinctCount = 1
      if needThirdPass:
        prefixSumBuckets(count2)
        for i in 0 ..< itemCount:
          let value = workA[i]
          let bucket = (value shr 20) and RadixMask
          let pos = count2[bucket]
          workB[pos] = value
          count2[bucket] = pos + 1
        for i in 1 ..< itemCount:
          if workB[i] != workB[i - 1]:
            inc distinctCount
      else:
        for i in 1 ..< itemCount:
          if workA[i] != workA[i - 1]:
            inc distinctCount

      appendIntLine(distinctCount)

  flushOutput()

main()
{.pop.}

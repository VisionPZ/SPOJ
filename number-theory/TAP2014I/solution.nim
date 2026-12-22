{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  chunkBytes = 65536
  segSize = 131072
  sievePrimeLimit = 251
  scanStart = 252
  maxRunCap = 512

proc readAllStdin(): string =
  result = newString(chunkBytes)
  var totalLen = 0
  while true:
    if totalLen == result.len:
      result.setLen(result.len + chunkBytes)
    let got = stdin.readBuffer(addr result[totalLen], result.len - totalLen)
    if got <= 0:
      break
    totalLen += got
  result.setLen(totalLen)

proc nextInt32(data: string, pos: var int): int32 {.inline.} =
  let dataLen = data.len
  while pos < dataLen:
    let ch = ord(data[pos])
    if ch >= 48 and ch <= 57:
      break
    inc(pos)
  var value: int32 = 0
  while pos < dataLen:
    let ch = ord(data[pos])
    if ch < 48 or ch > 57:
      break
    value = value * 10'i32 + int32(ch - 48)
    inc(pos)
  return value

proc appendInt(buf: var string, value: int) {.inline.} =
  if value == 0:
    buf.add('0')
    return
  var digits: array[16, char]
  var count = 0
  var cur = value
  while cur > 0:
    let nextVal = cur div 10
    digits[count] = chr(48 + (cur - nextVal * 10))
    inc(count)
    cur = nextVal
  while count > 0:
    dec(count)
    buf.add(digits[count])

proc lowerBound(arr: seq[int32], target: int32): int {.inline.} =
  var lo = 0
  var hi = arr.len
  while lo < hi:
    let mid = lo + ((hi - lo) shr 1)
    if arr[mid] < target:
      lo = mid + 1
    else:
      hi = mid
  return lo

proc buildOddPrimesDesc(primes: var array[64, int]): int =
  var isComp: array[sievePrimeLimit + 1, uint8]
  var p = 2
  while p * p <= sievePrimeLimit:
    if isComp[p] == 0'u8:
      var mult = p * p
      while mult <= sievePrimeLimit:
        isComp[mult] = 1'u8
        mult += p
    inc(p)
  var count = 0
  var cand = sievePrimeLimit
  while cand >= 3:
    if isComp[cand] == 0'u8:
      primes[count] = cand
      inc(count)
    cand -= 2
  return count

proc processRun(
  runStart: int32,
  runSpf: var array[maxRunCap, int32],
  runLen: int,
  lefts: var seq[int32],
  rights: var seq[int32],
  maxSpan: var int32
) =
  if runLen < 2:
    return
  for i in 0 ..< runLen - 1:
    let sFirst = int(runSpf[i])
    var req = i + sFirst
    if req >= runLen:
      continue
    for j in (i + 1) ..< runLen:
      let sCur = int(runSpf[j])
      if j - i < sCur:
        let need = j + sCur
        if need > req:
          req = need
          if req >= runLen:
            break
      if j >= req:
        lefts.add(runStart + int32(i))
        rights.add(runStart + int32(j))
        let span = int32(j - i)
        if span > maxSpan:
          maxSpan = span

proc main() =
  let inputData = readAllStdin()
  var pos = 0
  let queryCount = int(nextInt32(inputData, pos))
  var queriesA = newSeq[int32](queryCount)
  var queriesB = newSeq[int32](queryCount)
  var maxB: int32 = 0
  for idx in 0 ..< queryCount:
    let a = nextInt32(inputData, pos)
    let b = nextInt32(inputData, pos)
    queriesA[idx] = a
    queriesB[idx] = b
    if b > maxB:
      maxB = b

  var lefts = newSeqOfCap[int32](2500)
  var rights = newSeqOfCap[int32](2500)
  var maxSpan: int32 = 0

  if maxB >= scanStart:
    var oddPrimes: array[64, int]
    let primeCount = buildOddPrimesDesc(oddPrimes)
    var seg: array[segSize, uint8]
    var runSpf: array[maxRunCap, int32]
    var runStart: int32 = 0
    var runLen = 0
    var segLo = scanStart
    let limit = int(maxB)

    while segLo <= limit:
      var curLen = limit - segLo + 1
      if curLen > segSize:
        curLen = segSize
      var initIdx = 0
      while initIdx + 1 < curLen:
        seg[initIdx] = 2'u8
        seg[initIdx + 1] = 0'u8
        initIdx += 2
      if initIdx < curLen:
        seg[initIdx] = 2'u8

      for pi in 0 ..< primeCount:
        let p = oddPrimes[pi]
        let rem = segLo mod p
        var first = if rem == 0: 0 else: p - rem
        if ((segLo + first) and 1) == 0:
          first += p
        let step = p shl 1
        let pv = uint8(p)
        var j = first
        while j < curLen:
          seg[j] = pv
          j += step

      for j in 0 ..< curLen:
        let s = seg[j]
        if s != 0'u8:
          if runLen == 0:
            runStart = int32(segLo + j)
          runSpf[runLen] = int32(s)
          inc(runLen)
        elif runLen > 0:
          if runLen >= 2:
            processRun(runStart, runSpf, runLen, lefts, rights, maxSpan)
          runLen = 0

      segLo += segSize

    if runLen >= 2:
      processRun(runStart, runSpf, runLen, lefts, rights, maxSpan)

  var outBuf = newStringOfCap(flushBlockBytes)
  let totalIntervals = lefts.len
  for idx in 0 ..< queryCount:
    var ans = 0
    if totalIntervals > 0:
      let a = queriesA[idx]
      let b = queriesB[idx]
      if a < b:
        let lo = lowerBound(lefts, a)
        let hi = lowerBound(lefts, b + 1'i32)
        let safeEnd = b - maxSpan
        var mid = lo
        if safeEnd >= a:
          mid = lowerBound(lefts, safeEnd + 1'i32)
          if mid > hi:
            mid = hi
        ans = mid - lo
        for k in mid ..< hi:
          if rights[k] <= b:
            inc(ans)
    appendInt(outBuf, ans)
    outBuf.add('\n')
    if outBuf.len >= flushBlockBytes:
      stdout.write(outBuf)
      outBuf.setLen(0)
  if outBuf.len > 0:
    stdout.write(outBuf)

main()

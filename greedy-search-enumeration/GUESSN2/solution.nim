{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 131072
  MaxW = 16
  MaxQ = 126

type
  U128 = object
    hi: uint64
    lo: uint64

  S128 = object
    neg: bool
    mag: U128

  BucketArray = array[MaxW + 1, int]

var
  comb: array[MaxQ + 1, array[MaxW + 1, U128]]
  vol: array[MaxQ + 1, array[MaxW + 1, U128]]
  pow2: array[MaxQ + 1, U128]
  cur: array[MaxN, int32]
  rem: array[MaxN + 1, int8]
  mark: array[MaxN + 1, int32]
  cnt: BucketArray
  splitY: BucketArray
  need: BucketArray
  stamp: int32
  inLine = ""
  inPos = 0
  tokBuf = ""
  queryBuf = newStringOfCap(1 shl 20)

proc u128Zero(): U128 =
  result.hi = 0'u64
  result.lo = 0'u64

proc u128From(value: uint64): U128 =
  result.hi = 0'u64
  result.lo = value

proc isZero(a: U128): bool =
  (a.hi or a.lo) == 0'u64

proc cmpU128(a, b: U128): int =
  if a.hi < b.hi: return -1
  if a.hi > b.hi: return 1
  if a.lo < b.lo: return -1
  if a.lo > b.lo: return 1
  0

proc addU128(a, b: U128): U128 =
  let lo = a.lo + b.lo
  let carry = if lo < a.lo: 1'u64 else: 0'u64
  result.lo = lo
  result.hi = a.hi + b.hi + carry

proc subU128(a, b: U128): U128 =
  let borrow = if a.lo < b.lo: 1'u64 else: 0'u64
  result.lo = a.lo - b.lo
  result.hi = a.hi - b.hi - borrow

proc shl1U128(a: U128): U128 =
  result.hi = (a.hi shl 1) or (a.lo shr 63)
  result.lo = a.lo shl 1

proc mul64Pair(a, b: uint64): tuple[hi, lo: uint64] =
  let aLo = a and 0xFFFFFFFF'u64
  let aHi = a shr 32
  let bLo = b and 0xFFFFFFFF'u64
  let bHi = b shr 32
  let p0 = aLo * bLo
  let p1 = aLo * bHi
  let p2 = aHi * bLo
  let p3 = aHi * bHi
  let mid = (p0 shr 32) + (p1 and 0xFFFFFFFF'u64) + (p2 and 0xFFFFFFFF'u64)
  result.lo = (p0 and 0xFFFFFFFF'u64) or (mid shl 32)
  result.hi = p3 + (p1 shr 32) + (p2 shr 32) + (mid shr 32)

proc mulU128U64(a: U128, b: uint64): U128 =
  let lowPart = mul64Pair(a.lo, b)
  result.lo = lowPart.lo
  result.hi = lowPart.hi + a.hi * b

proc makeS128(neg: bool, mag: U128): S128 =
  if isZero(mag):
    result.neg = false
    result.mag = u128Zero()
  else:
    result.neg = neg
    result.mag = mag

proc addS128(a, b: S128): S128 =
  if a.neg == b.neg:
    return makeS128(a.neg, addU128(a.mag, b.mag))
  let order = cmpU128(a.mag, b.mag)
  if order == 0:
    return makeS128(false, u128Zero())
  if order > 0:
    return makeS128(a.neg, subU128(a.mag, b.mag))
  makeS128(b.neg, subU128(b.mag, a.mag))

proc initTables() =
  pow2[0] = u128From(1'u64)
  for q in 1 .. MaxQ:
    pow2[q] = shl1U128(pow2[q - 1])
  for q in 0 .. MaxQ:
    comb[q][0] = u128From(1'u64)
    if q > 0:
      let limit = if q < MaxW: q else: MaxW
      for r in 1 .. limit:
        comb[q][r] = addU128(comb[q - 1][r - 1], comb[q - 1][r])
    vol[q][0] = comb[q][0]
    for r in 1 .. MaxW:
      vol[q][r] = addU128(vol[q][r - 1], comb[q][r])

proc totalAlive(buckets: BucketArray, maxLie: int): int =
  result = 0
  for r in 0 .. maxLie:
    result += buckets[r]

proc topPairTripleBound(buckets: BucketArray, maxLie: int): int =
  var found = 0
  var total = 0
  var r = maxLie
  while r >= 0 and found < 3:
    var take = 3 - found
    if take > buckets[r]:
      take = buckets[r]
    total += r * take
    found += take
    dec r
  if found <= 1:
    return 0
  if found == 2:
    return total + 1
  total + 2

proc phiOf(q: int, buckets: BucketArray, maxLie: int): U128 =
  result = u128Zero()
  for r in 0 .. maxLie:
    if buckets[r] > 0:
      result = addU128(result, mulU128U64(vol[q][r], uint64(buckets[r])))

proc minQueries(buckets: BucketArray, maxLie: int): int =
  let alive = totalAlive(buckets, maxLie)
  if alive <= 1:
    return 0
  if alive == 2:
    return topPairTripleBound(buckets, maxLie)
  var q = topPairTripleBound(buckets, maxLie)
  if q < 1:
    q = 1
  while q < MaxQ and cmpU128(phiOf(q, buckets, maxLie), pow2[q]) > 0:
    inc q
  q

proc stepBuckets(src: BucketArray, pick: BucketArray, ansYes: bool, maxLie: int, dst: var BucketArray) =
  for r in 0 .. maxLie:
    dst[r] = 0
  for r in 0 .. maxLie:
    let stay = if ansYes: pick[r] else: src[r] - pick[r]
    let drop = if ansYes: src[r] - pick[r] else: pick[r]
    dst[r] += stay
    if r > 0:
      dst[r - 1] += drop

proc weightedDelta(count: int, chosen: int, weight: U128): S128 =
  let doubled = chosen * 2
  if doubled >= count:
    let diff = uint64(doubled - count)
    return makeS128(false, mulU128U64(weight, diff))
  let diff = uint64(count - doubled)
  makeS128(true, mulU128U64(weight, diff))

proc bestPickForBucket(count: int, weight: U128, diff: S128): int =
  let base = makeS128(false, mulU128U64(weight, uint64(count)))
  let negDiff = makeS128(not diff.neg, diff.mag)
  let target = addS128(base, negDiff)
  var k0 = 0
  if (not target.neg) and (not isZero(target.mag)):
    var lo = 0
    var hi = count
    while lo < hi:
      let mid = (lo + hi + 1) shr 1
      let prod = mulU128U64(weight, uint64(mid * 2))
      if cmpU128(prod, target.mag) <= 0:
        lo = mid
      else:
        hi = mid - 1
    k0 = lo
  result = k0
  var bestAbs = addS128(diff, weightedDelta(count, k0, weight)).mag
  if k0 < count:
    let alt = addS128(diff, weightedDelta(count, k0 + 1, weight)).mag
    if cmpU128(alt, bestAbs) < 0:
      result = k0 + 1

proc greedyFrom(src: BucketArray, q: int, maxLie: int, order: array[MaxW + 1, int], startIdx: int, dst: var BucketArray) =
  let prevQ = q - 1
  var diff = makeS128(false, u128Zero())
  for i in 0 ..< startIdx:
    let r = order[i]
    if src[r] > 0:
      diff = addS128(diff, weightedDelta(src[r], dst[r], comb[prevQ][r]))
  for i in startIdx .. maxLie:
    let r = order[i]
    let c = src[r]
    if c == 0:
      dst[r] = 0
      continue
    let wt = comb[prevQ][r]
    if isZero(wt):
      dst[r] = c shr 1
      continue
    let k = bestPickForBucket(c, wt, diff)
    dst[r] = k
    diff = addS128(diff, weightedDelta(c, k, wt))

proc ensureNonTrivial(src: BucketArray, alive: int, maxLie: int, pick: var BucketArray) =
  var picked = 0
  for r in 0 .. maxLie:
    picked += pick[r]
  if picked == 0:
    for r in 0 .. maxLie:
      if src[r] > 0:
        pick[r] = 1
        return
  elif picked == alive:
    for r in 0 .. maxLie:
      if src[r] > 0:
        dec pick[r]
        return

proc evaluateSplit(src: BucketArray, pick: BucketArray, alive: int, maxLie: int, outQ: var int, outPhi: var U128): bool =
  var picked = 0
  for r in 0 .. maxLie:
    picked += pick[r]
  if picked <= 0 or picked >= alive:
    return false
  var yesBuckets: BucketArray
  var noBuckets: BucketArray
  stepBuckets(src, pick, true, maxLie, yesBuckets)
  stepBuckets(src, pick, false, maxLie, noBuckets)
  let qYes = minQueries(yesBuckets, maxLie)
  let qNo = minQueries(noBuckets, maxLie)
  outQ = if qYes >= qNo: qYes else: qNo
  let phiYes = phiOf(outQ, yesBuckets, maxLie)
  let phiNo = phiOf(outQ, noBuckets, maxLie)
  outPhi = if cmpU128(phiYes, phiNo) >= 0: phiYes else: phiNo
  true

proc chooseSplit(alive: int, maxLie: int) =
  for r in 0 .. maxLie:
    splitY[r] = 0
  if alive == 2:
    var r = maxLie
    while r >= 0:
      if cnt[r] > 0:
        splitY[r] = 1
        return
      dec r
    return
  let q = minQueries(cnt, maxLie)
  let prevQ = q - 1
  var order: array[MaxW + 1, int]
  for r in 0 .. maxLie:
    order[r] = r
  for i in 1 .. maxLie:
    let key = order[i]
    var j = i - 1
    while j >= 0:
      let curIdx = order[j]
      let c = cmpU128(comb[prevQ][curIdx], comb[prevQ][key])
      if c < 0 or (c == 0 and curIdx < key):
        order[j + 1] = curIdx
        dec j
      else:
        break
    order[j + 1] = key
  var basePick: BucketArray
  greedyFrom(cnt, q, maxLie, order, 0, basePick)
  ensureNonTrivial(cnt, alive, maxLie, basePick)
  splitY = basePick
  var bestQ = 0
  var bestPhi = u128Zero()
  discard evaluateSplit(cnt, basePick, alive, maxLie, bestQ, bestPhi)
  if bestQ >= q:
    var trial: BucketArray
    var trialQ = 0
    var trialPhi = u128Zero()
    for i in 0 .. maxLie:
      let r0 = order[i]
      if cnt[r0] == 0:
        continue
      for stepDelta in [-2, -1, 1, 2]:
        let nv = basePick[r0] + stepDelta
        if nv < 0 or nv > cnt[r0]:
          continue
        trial = basePick
        trial[r0] = nv
        greedyFrom(cnt, q, maxLie, order, i + 1, trial)
        if evaluateSplit(cnt, trial, alive, maxLie, trialQ, trialPhi):
          if trialQ < bestQ or (trialQ == bestQ and cmpU128(trialPhi, bestPhi) < 0):
            bestQ = trialQ
            bestPhi = trialPhi
            splitY = trial
    var highR = maxLie
    while highR >= 0 and cnt[highR] == 0:
      dec highR
    if highR >= 0:
      var pos = 0
      while pos <= maxLie and order[pos] != highR:
        inc pos
      for stepDelta in [-2, -1, 1, 2]:
        let nv = basePick[highR] + stepDelta
        if nv < 0 or nv > cnt[highR]:
          continue
        trial = basePick
        trial[highR] = nv
        greedyFrom(cnt, q, maxLie, order, pos + 1, trial)
        if evaluateSplit(cnt, trial, alive, maxLie, trialQ, trialPhi):
          if trialQ < bestQ or (trialQ == bestQ and cmpU128(trialPhi, bestPhi) < 0):
            bestQ = trialQ
            bestPhi = trialPhi
            splitY = trial

proc readToken(token: var string): bool =
  setLen(token, 0)
  while true:
    while inPos < inLine.len and inLine[inPos] <= ' ':
      inc inPos
    if inPos < inLine.len:
      let startPos = inPos
      while inPos < inLine.len and inLine[inPos] > ' ':
        inc inPos
      token = inLine[startPos ..< inPos]
      return true
    if not readLine(stdin, inLine):
      return false
    inPos = 0

proc readInt(value: var int): bool =
  if not readToken(tokBuf):
    return false
  var parsed = 0
  for ch in tokBuf:
    parsed = parsed * 10 + ord(ch) - 48
  value = parsed
  true

proc appendNumber(buf: var string, value: int) =
  if value == 0:
    buf.add('0')
    return
  var digits: array[16, char]
  var n = value
  var length = 0
  while n > 0:
    let nextN = n div 10
    digits[length] = chr(48 + (n - nextN * 10))
    n = nextN
    inc length
  while length > 0:
    dec length
    buf.add(digits[length])

proc sendAnswer(value: int) =
  setLen(queryBuf, 0)
  queryBuf.add("ANSWER ")
  appendNumber(queryBuf, value)
  queryBuf.add('\n')
  write(stdout, queryBuf)
  flushFile(stdout)

proc playGame(): bool =
  write(stdout, "START_GAME\n")
  flushFile(stdout)
  var n = 0
  var maxLie = 0
  var maxQueries = 0
  if not readInt(n) or not readInt(maxLie) or not readInt(maxQueries):
    return false
  if maxLie > MaxW:
    maxLie = MaxW
  for r in 0 .. maxLie:
    cnt[r] = 0
  for i in 0 ..< n:
    let candidate = i + 1
    cur[i] = int32(candidate)
    rem[candidate] = int8(maxLie)
  var curLen = n
  cnt[maxLie] = n
  var used = 0
  while true:
    if curLen == 1:
      sendAnswer(int(cur[0]))
      return true
    if curLen == 0 or used >= maxQueries:
      sendAnswer(0)
      return true
    chooseSplit(curLen, maxLie)
    var selected = 0
    for r in 0 .. maxLie:
      selected += splitY[r]
    if selected > (curLen shr 1):
      selected = curLen - selected
      for r in 0 .. maxLie:
        need[r] = cnt[r] - splitY[r]
    else:
      for r in 0 .. maxLie:
        need[r] = splitY[r]
    inc stamp
    setLen(queryBuf, 0)
    queryBuf.add("QUERY ")
    appendNumber(queryBuf, selected)
    for i in 0 ..< curLen:
      let candidate = int(cur[i])
      let r = int(rem[candidate])
      if need[r] > 0:
        dec need[r]
        mark[candidate] = stamp
        queryBuf.add(' ')
        appendNumber(queryBuf, candidate)
    queryBuf.add('\n')
    write(stdout, queryBuf)
    flushFile(stdout)
    inc used
    if not readToken(tokBuf):
      return false
    let ansYes = tokBuf[0] == 'Y' or tokBuf[0] == 'y'
    for r in 0 .. maxLie:
      cnt[r] = 0
    var nextLen = 0
    for i in 0 ..< curLen:
      let candidate = int(cur[i])
      let inQuery = mark[candidate] == stamp
      if inQuery != ansYes:
        rem[candidate] = int8(int(rem[candidate]) - 1)
      let left = int(rem[candidate])
      if left >= 0:
        cur[nextLen] = int32(candidate)
        inc nextLen
        inc cnt[left]
    curLen = nextLen

proc main() =
  initTables()
  var gameCount = 0
  if not readInt(gameCount):
    return
  for _ in 0 ..< gameCount:
    if not playGame():
      return

main()

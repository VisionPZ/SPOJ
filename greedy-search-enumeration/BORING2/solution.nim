{.push checks: off.}
{.push stackTrace: off.}
{.push lineTrace: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxLimbs = 8
const chunkLimit = 1000000

type
  BigNum = object
    limb: array[0 .. maxLimbs, uint64]
    len: int

proc mulHigh(leftValue, rightValue: uint64, lowValue: var uint64): uint64 {.inline.} =
  {.emit: """
  unsigned __int128 product = (unsigned __int128)`leftValue` * (unsigned __int128)`rightValue`;
  *`lowValue` = (unsigned long long)product;
  `result` = (unsigned long long)(product >> 64);
  """.}

proc divMod128(highValue, lowValue, divisorValue: uint64, remainderValue: var uint64): uint64 {.inline.} =
  {.emit: """
  unsigned __int128 dividend = ((unsigned __int128)`highValue` << 64) | (unsigned __int128)`lowValue`;
  `result` = (unsigned long long)(dividend / (unsigned __int128)`divisorValue`);
  *`remainderValue` = (unsigned long long)(dividend % (unsigned __int128)`divisorValue`);
  """.}

proc montRunChunks(
  r: ptr uint64,
  p: ptr uint64,
  limbs: int,
  invP: uint64,
  chunks: ptr uint64,
  chunkCount: int,
  tailProd: uint64
) {.inline.} =
  {.emit: """
  NU64 *R = `r`;
  const NU64 *P = `p`;
  int L = (int)`limbs`;
  NU64 inv = `invP`;
  const NU64 *C = `chunks`;
  int n = (int)`chunkCount`;
  if (L == 6) {
    unsigned long long r0 = R[0], r1 = R[1], r2 = R[2], r3 = R[3], r4 = R[4], r5 = R[5];
    unsigned long long p0 = P[0], p1 = P[1], p2 = P[2], p3 = P[3], p4 = P[4], p5 = P[5];
    for (int idx = 0; idx <= n; ++idx) {
      unsigned long long c = (idx < n) ? C[idx] : `tailProd`;
      if (idx == n && c <= 1ULL) break;
      unsigned __int128 pr, rd;
      unsigned long long t, c1, c2, q;
      pr = (unsigned __int128)r0 * c;
      t = (unsigned long long)pr; c1 = (unsigned long long)(pr >> 64);
      q = t * inv;
      rd = (unsigned __int128)t + (unsigned __int128)q * p0;
      c2 = (unsigned long long)(rd >> 64);

      pr = (unsigned __int128)r1 * c + c1;
      t = (unsigned long long)pr; c1 = (unsigned long long)(pr >> 64);
      rd = (unsigned __int128)t + (unsigned __int128)q * p1 + c2;
      r0 = (unsigned long long)rd; c2 = (unsigned long long)(rd >> 64);

      pr = (unsigned __int128)r2 * c + c1;
      t = (unsigned long long)pr; c1 = (unsigned long long)(pr >> 64);
      rd = (unsigned __int128)t + (unsigned __int128)q * p2 + c2;
      r1 = (unsigned long long)rd; c2 = (unsigned long long)(rd >> 64);

      pr = (unsigned __int128)r3 * c + c1;
      t = (unsigned long long)pr; c1 = (unsigned long long)(pr >> 64);
      rd = (unsigned __int128)t + (unsigned __int128)q * p3 + c2;
      r2 = (unsigned long long)rd; c2 = (unsigned long long)(rd >> 64);

      pr = (unsigned __int128)r4 * c + c1;
      t = (unsigned long long)pr; c1 = (unsigned long long)(pr >> 64);
      rd = (unsigned __int128)t + (unsigned __int128)q * p4 + c2;
      r3 = (unsigned long long)rd; c2 = (unsigned long long)(rd >> 64);

      pr = (unsigned __int128)r5 * c + c1;
      t = (unsigned long long)pr; c1 = (unsigned long long)(pr >> 64);
      rd = (unsigned __int128)t + (unsigned __int128)q * p5 + c2;
      r4 = (unsigned long long)rd; c2 = (unsigned long long)(rd >> 64);

      unsigned __int128 last = (unsigned __int128)c1 + c2;
      r5 = (unsigned long long)last;
      unsigned long long hi = (unsigned long long)(last >> 64);
      if (__builtin_expect(hi || r5 >= p5, 0)) {
        int ge = (hi != 0);
        if (!ge) {
          if (r5 != p5) ge = (r5 > p5);
          else if (r4 != p4) ge = (r4 > p4);
          else if (r3 != p3) ge = (r3 > p3);
          else if (r2 != p2) ge = (r2 > p2);
          else if (r1 != p1) ge = (r1 > p1);
          else ge = (r0 >= p0);
        }
        if (ge) {
          unsigned __int128 d;
          unsigned long long bw = 0;
          d = (unsigned __int128)r0 - p0; r0 = (unsigned long long)d; bw = (unsigned long long)(d >> 127);
          d = (unsigned __int128)r1 - p1 - bw; r1 = (unsigned long long)d; bw = (unsigned long long)(d >> 127);
          d = (unsigned __int128)r2 - p2 - bw; r2 = (unsigned long long)d; bw = (unsigned long long)(d >> 127);
          d = (unsigned __int128)r3 - p3 - bw; r3 = (unsigned long long)d; bw = (unsigned long long)(d >> 127);
          d = (unsigned __int128)r4 - p4 - bw; r4 = (unsigned long long)d; bw = (unsigned long long)(d >> 127);
          d = (unsigned __int128)r5 - p5 - bw; r5 = (unsigned long long)d;
        }
      }
    }
    R[0] = r0; R[1] = r1; R[2] = r2; R[3] = r3; R[4] = r4; R[5] = r5;
  } else {
    for (int idx = 0; idx <= n; ++idx) {
      unsigned long long c = (idx < n) ? C[idx] : `tailProd`;
      if (idx == n && c <= 1ULL) break;
      unsigned __int128 pr = (unsigned __int128)R[0] * c;
      unsigned long long t = (unsigned long long)pr;
      unsigned long long c1 = (unsigned long long)(pr >> 64);
      unsigned long long q = t * inv;
      unsigned __int128 rd = (unsigned __int128)t + (unsigned __int128)q * P[0];
      unsigned long long c2 = (unsigned long long)(rd >> 64);
      for (int i = 1; i < L; ++i) {
        pr = (unsigned __int128)R[i] * c + c1;
        t = (unsigned long long)pr;
        c1 = (unsigned long long)(pr >> 64);
        rd = (unsigned __int128)t + (unsigned __int128)q * P[i] + c2;
        R[i - 1] = (unsigned long long)rd;
        c2 = (unsigned long long)(rd >> 64);
      }
      unsigned __int128 last = (unsigned __int128)c1 + c2;
      R[L - 1] = (unsigned long long)last;
      unsigned long long hi = (unsigned long long)(last >> 64);
      int ge = (hi != 0);
      if (!ge) {
        for (int i = L - 1; i >= 0; --i) {
          if (R[i] != P[i]) { ge = (R[i] > P[i]); break; }
          if (i == 0) ge = 1;
        }
      }
      if (ge) {
        unsigned long long bw = 0;
        for (int i = 0; i < L; ++i) {
          unsigned __int128 d = (unsigned __int128)R[i] - P[i] - bw;
          R[i] = (unsigned long long)d;
          bw = (unsigned long long)(d >> 127);
        }
      }
    }
  }
  """.}

proc montMulFull(
  outArr: ptr uint64,
  a: ptr uint64,
  b: ptr uint64,
  p: ptr uint64,
  limbs: int,
  invP: uint64
) {.inline.} =
  {.emit: """
  NU64 T[10];
  int L = (int)`limbs`;
  for (int i = 0; i <= L + 1; ++i) T[i] = 0;
  const NU64 *A = `a`;
  const NU64 *B = `b`;
  const NU64 *P = `p`;
  NU64 inv = `invP`;
  for (int i = 0; i < L; ++i) {
    unsigned long long bi = B[i];
    unsigned long long c1 = 0;
    for (int j = 0; j < L; ++j) {
      unsigned __int128 pr = (unsigned __int128)A[j] * bi + T[j] + c1;
      T[j] = (unsigned long long)pr;
      c1 = (unsigned long long)(pr >> 64);
    }
    unsigned __int128 s1 = (unsigned __int128)T[L] + c1;
    T[L] = (unsigned long long)s1;
    unsigned long long cTop = (unsigned long long)(s1 >> 64);
    unsigned long long q = T[0] * inv;
    unsigned __int128 rd = (unsigned __int128)T[0] + (unsigned __int128)q * P[0];
    unsigned long long c2 = (unsigned long long)(rd >> 64);
    for (int j = 1; j < L; ++j) {
      rd = (unsigned __int128)T[j] + (unsigned __int128)q * P[j] + c2;
      T[j - 1] = (unsigned long long)rd;
      c2 = (unsigned long long)(rd >> 64);
    }
    unsigned __int128 s2 = (unsigned __int128)T[L] + c2;
    T[L - 1] = (unsigned long long)s2;
    T[L] = cTop + (unsigned long long)(s2 >> 64);
  }
  int ge = (T[L] != 0);
  if (!ge) {
    for (int i = L - 1; i >= 0; --i) {
      if (T[i] != P[i]) { ge = (T[i] > P[i]); break; }
      if (i == 0) ge = 1;
    }
  }
  if (ge) {
    unsigned long long bw = 0;
    for (int i = 0; i < L; ++i) {
      unsigned __int128 d = (unsigned __int128)T[i] - P[i] - bw;
      `outArr`[i] = (unsigned long long)d;
      bw = (unsigned long long)(d >> 127);
    }
  } else {
    for (int i = 0; i < L; ++i) `outArr`[i] = T[i];
  }
  """.}

proc montInv64(p0: uint64): uint64 {.inline.} =
  var x = 1'u64
  for i in 0 .. 5:
    x = x * (2'u64 - p0 * x)
  return 0'u64 - x

proc makeSmall(value: uint64): BigNum =
  result.len = 1
  result.limb[0] = value

proc trim(value: var BigNum) =
  while value.len > 1 and value.limb[value.len - 1] == 0:
    value.len -= 1

proc parseDecimal(text: string): BigNum =
  result.len = 1
  result.limb[0] = 0
  for characterIndex in 0 .. text.len - 1:
    var carry = uint64(int(text[characterIndex]) - 48)
    for limbIndex in 0 .. result.len - 1:
      var lowValue: uint64
      let highValue = mulHigh(result.limb[limbIndex], 10'u64, lowValue)
      let sumValue = lowValue + carry
      result.limb[limbIndex] = sumValue
      carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
    if carry != 0:
      result.limb[result.len] = carry
      result.len += 1
  trim(result)

proc compareBig(left, right: BigNum): int =
  if left.len != right.len:
    return if left.len < right.len: -1 else: 1
  for limbIndex in countdown(left.len - 1, 0):
    if left.limb[limbIndex] != right.limb[limbIndex]:
      return if left.limb[limbIndex] < right.limb[limbIndex]: -1 else: 1
  return 0

proc addBig(left, right: BigNum): BigNum =
  let lengthValue = max(left.len, right.len)
  var carry = 0'u64
  for limbIndex in 0 .. lengthValue - 1:
    var sumValue = carry
    if limbIndex < left.len:
      let leftValue = left.limb[limbIndex]
      sumValue = sumValue + leftValue
      carry = if sumValue < leftValue: 1'u64 else: 0'u64
    else:
      carry = 0
    if limbIndex < right.len:
      let rightValue = right.limb[limbIndex]
      let previous = sumValue
      sumValue = sumValue + rightValue
      if sumValue < previous:
        carry = 1
    result.limb[limbIndex] = sumValue
  result.len = lengthValue
  if carry != 0:
    result.limb[result.len] = carry
    result.len += 1

proc subtractBig(left, right: BigNum): BigNum =
  var borrow = 0'u64
  result.len = left.len
  for limbIndex in 0 .. left.len - 1:
    let leftValue = left.limb[limbIndex]
    var difference = leftValue - borrow
    var nextBorrow = if difference > leftValue: 1'u64 else: 0'u64
    if limbIndex < right.len:
      let rightValue = right.limb[limbIndex]
      let previous = difference
      difference = difference - rightValue
      if difference > previous:
        nextBorrow = 1
    result.limb[limbIndex] = difference
    borrow = nextBorrow
  trim(result)

proc isEven(value: BigNum): bool {.inline.} =
  return (value.limb[0] and 1'u64) == 0

proc shiftRightOne(value: BigNum): BigNum =
  result.len = value.len
  var carryDown = 0'u64
  for limbIndex in countdown(value.len - 1, 0):
    result.limb[limbIndex] = (value.limb[limbIndex] shr 1) or carryDown
    carryDown = value.limb[limbIndex] shl 63
  trim(result)

proc subtractMod(left, right, modulus: BigNum): BigNum =
  if compareBig(left, right) >= 0:
    return subtractBig(left, right)
  return subtractBig(addBig(modulus, left), right)

proc inverseMod(value, modulus: BigNum): BigNum =
  let oneValue = makeSmall(1)
  var upper = value
  var lower = modulus
  var upperCoefficient = makeSmall(1)
  var lowerCoefficient = makeSmall(0)
  while compareBig(upper, oneValue) != 0 and compareBig(lower, oneValue) != 0:
    while isEven(upper):
      upper = shiftRightOne(upper)
      if isEven(upperCoefficient):
        upperCoefficient = shiftRightOne(upperCoefficient)
      else:
        upperCoefficient = shiftRightOne(addBig(upperCoefficient, modulus))
    while isEven(lower):
      lower = shiftRightOne(lower)
      if isEven(lowerCoefficient):
        lowerCoefficient = shiftRightOne(lowerCoefficient)
      else:
        lowerCoefficient = shiftRightOne(addBig(lowerCoefficient, modulus))
    if compareBig(upper, lower) >= 0:
      upper = subtractBig(upper, lower)
      upperCoefficient = subtractMod(upperCoefficient, lowerCoefficient, modulus)
    else:
      lower = subtractBig(lower, upper)
      lowerCoefficient = subtractMod(lowerCoefficient, upperCoefficient, modulus)
  var resultValue = upperCoefficient
  if compareBig(upper, oneValue) != 0:
    resultValue = lowerCoefficient
  while compareBig(resultValue, modulus) >= 0:
    resultValue = subtractBig(resultValue, modulus)
  return resultValue

proc appendBigDecimal(value: BigNum, outputBuffer: var string) =
  var current = value
  var groups: array[0 .. 11, uint64]
  var groupCount = 0
  while true:
    var quotient = BigNum()
    quotient.len = current.len
    var carry = 0'u64
    for limbIndex in countdown(current.len - 1, 0):
      var remainderValue: uint64
      quotient.limb[limbIndex] = divMod128(carry, current.limb[limbIndex], 1000000000'u64, remainderValue)
      carry = remainderValue
    trim(quotient)
    groups[groupCount] = carry
    groupCount += 1
    current = quotient
    if current.len == 1 and current.limb[0] == 0:
      break
  outputBuffer.add $groups[groupCount - 1]
  for groupIndex in countdown(groupCount - 2, 0):
    var groupText = $groups[groupIndex]
    while groupText.len < 9:
      groupText = "0" & groupText
    outputBuffer.add groupText

proc doubleModLimbs(a: var array[0 .. maxLimbs, uint64], p: array[0 .. maxLimbs, uint64], L: int) {.inline.} =
  var carry = 0'u64
  for i in 0 ..< L:
    let nextCarry = a[i] shr 63
    a[i] = (a[i] shl 1) or carry
    carry = nextCarry
  var ge = carry != 0'u64
  if not ge:
    for i in countdown(L - 1, 0):
      if a[i] != p[i]:
        ge = a[i] > p[i]
        break
      if i == 0:
        ge = true
  if ge:
    var bw = 0'u64
    for i in 0 ..< L:
      let ai = a[i]
      let pi = p[i]
      let d1 = ai - pi
      let b1 = if d1 > ai: 1'u64 else: 0'u64
      let d2 = d1 - bw
      let b2 = if d2 > d1: 1'u64 else: 0'u64
      a[i] = d2
      bw = b1 or b2

proc pow2StepsMod(steps: int, p: array[0 .. maxLimbs, uint64], L: int, invP: uint64): array[0 .. maxLimbs, uint64] =
  var rMont: array[0 .. maxLimbs, uint64]
  rMont[0] = 1'u64
  for b in 0 ..< 64 * L:
    doubleModLimbs(rMont, p, L)
  var baseMont = rMont
  for b in 0 ..< 64:
    doubleModLimbs(baseMont, p, L)
  var acc = rMont
  var tmp: array[0 .. maxLimbs, uint64]
  var e = steps
  while e > 0:
    if (e and 1) != 0:
      montMulFull(addr tmp[0], addr acc[0], addr baseMont[0], unsafeAddr p[0], L, invP)
      acc = tmp
    e = e shr 1
    if e > 0:
      montMulFull(addr tmp[0], addr baseMont[0], addr baseMont[0], unsafeAddr p[0], L, invP)
      baseMont = tmp
  var oneArr: array[0 .. maxLimbs, uint64]
  oneArr[0] = 1'u64
  montMulFull(addr result[0], addr acc[0], addr oneArr[0], unsafeAddr p[0], L, invP)

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[startPos .. pos - 1]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = nextInt(inputData, scanPos)
var limitNumbers = newSeq[BigNum](testCount)
var primeNumbers = newSeq[BigNum](testCount)
var missingCounts = newSeq[int](testCount)
var maximumTail = 0
for caseIndex in 0 .. testCount - 1:
  let nStr = nextToken(inputData, scanPos)
  let pStr = nextToken(inputData, scanPos)
  limitNumbers[caseIndex] = parseDecimal(nStr)
  primeNumbers[caseIndex] = parseDecimal(pStr)
  if compareBig(limitNumbers[caseIndex], primeNumbers[caseIndex]) >= 0:
    missingCounts[caseIndex] = -1
    continue
  let missingValue = subtractBig(subtractBig(primeNumbers[caseIndex], limitNumbers[caseIndex]), makeSmall(1))
  let missingCount = int(missingValue.limb[0])
  missingCounts[caseIndex] = missingCount
  if missingCount > maximumTail:
    maximumTail = missingCount

var chunkProduct: array[0 .. chunkLimit, uint64]
var chunkEnd: array[0 .. chunkLimit, int32]
var chunkTotal = 0

proc buildChunks(maximumValue: int) =
  var factorValue = 1
  while factorValue <= maximumValue:
    var productValue = 1'u64
    var endValue = factorValue
    while endValue <= maximumValue and productValue <= (0xFFFFFFFFFFFFFFFF'u64 div uint64(endValue)):
      productValue = productValue * uint64(endValue)
      endValue += 1
    chunkProduct[chunkTotal] = productValue
    chunkEnd[chunkTotal] = int32(endValue - 1)
    chunkTotal += 1
    factorValue = endValue

buildChunks(maximumTail)

for caseIndex in 0 .. testCount - 1:
  if missingCounts[caseIndex] < 0:
    appendOutput("0\n")
    continue
  let missingCount = missingCounts[caseIndex]
  let primeModulus = primeNumbers[caseIndex]
  if missingCount == 0:
    appendBigDecimal(subtractBig(primeModulus, makeSmall(1)), outputBuffer)
    outputBuffer.add '\n'
    continue
  if primeModulus.len == 1 and primeModulus.limb[0] == 2'u64:
    appendOutput("1\n")
    continue
  var lo = 0
  var hi = chunkTotal
  while lo < hi:
    let mid = (lo + hi) shr 1
    if int(chunkEnd[mid]) <= missingCount:
      lo = mid + 1
    else:
      hi = mid
  let fullChunks = lo
  let startFactor = if fullChunks > 0: int(chunkEnd[fullChunks - 1]) + 1 else: 1
  var tailProd = 1'u64
  for fv in startFactor .. missingCount:
    tailProd = tailProd * uint64(fv)
  let totalSteps = fullChunks + (if tailProd > 1'u64: 1 else: 0)
  let L = primeModulus.len
  let invP = montInv64(primeModulus.limb[0])
  var residue = pow2StepsMod(totalSteps, primeModulus.limb, L, invP)
  montRunChunks(addr residue[0], unsafeAddr primeModulus.limb[0], L, invP, addr chunkProduct[0], fullChunks, tailProd)
  var tailValue = BigNum()
  tailValue.len = L
  for i in 0 ..< L:
    tailValue.limb[i] = residue[i]
  trim(tailValue)
  if tailValue.len == 1 and tailValue.limb[0] == 0'u64:
    appendOutput("0\n")
    continue
  let inverseValue = inverseMod(tailValue, primeModulus)
  if (missingCount and 1) == 0:
    appendBigDecimal(subtractBig(primeModulus, inverseValue), outputBuffer)
  else:
    appendBigDecimal(inverseValue, outputBuffer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

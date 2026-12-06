{.push checks: off.}
{.passC: "-O3".}

const limbCapacity = 4810
const chunkCapacity = 16384
const poolCapacity = 160000
const digitCapacity = 10005
const flushBlockBytes = 1 shl 20

{.emit: """
enum { BC_MAX = 4810 };
static unsigned long long bc_un[BC_MAX + 2];
static unsigned long long bc_vn[BC_MAX + 2];

static void bc_mul_add(unsigned long long *limbs, long long length, unsigned long long multiplier, unsigned long long addend, long long *outLength) {
  unsigned __int128 carry = addend;
  for (long long i = 0; i < length; i++) {
    unsigned __int128 cur = (unsigned __int128)limbs[i] * multiplier + carry;
    limbs[i] = (unsigned long long)cur;
    carry = cur >> 64;
  }
  long long len = length;
  while (carry) { limbs[len++] = (unsigned long long)carry; carry >>= 64; }
  *outLength = len;
}

static void bc_multiply(const unsigned long long *a, long long an, const unsigned long long *b, long long bn, unsigned long long *out) {
  for (long long i = 0; i < an + bn; i++) out[i] = 0;
  for (long long i = 0; i < an; i++) {
    unsigned long long ai = a[i];
    if (!ai) continue;
    unsigned __int128 carry = 0;
    for (long long j = 0; j < bn; j++) {
      unsigned __int128 cur = (unsigned __int128)ai * b[j] + out[i + j] + carry;
      out[i + j] = (unsigned long long)cur;
      carry = cur >> 64;
    }
    out[i + bn] = (unsigned long long)carry;
  }
}

static unsigned long long bc_div_small(unsigned long long *limbs, long long length, unsigned long long divisor) {
  unsigned __int128 rem = 0;
  for (long long i = length - 1; i >= 0; i--) {
    unsigned __int128 cur = (rem << 64) | limbs[i];
    limbs[i] = (unsigned long long)(cur / divisor);
    rem = cur % divisor;
  }
  return (unsigned long long)rem;
}

static void bc_div_mod(const unsigned long long *u, long long n, const unsigned long long *v, long long m, unsigned long long *quotient, unsigned long long *remainder) {
  for (long long i = 0; i <= n; i++) bc_un[i] = 0;
  if (m == 1) {
    unsigned long long d = v[0];
    unsigned __int128 rem = 0;
    for (long long i = n - 1; i >= 0; i--) {
      unsigned __int128 cur = (rem << 64) | u[i];
      quotient[i] = (unsigned long long)(cur / d);
      rem = cur % d;
    }
    remainder[0] = (unsigned long long)rem;
    return;
  }
  int shift = __builtin_clzll(v[m - 1]);
  if (shift) {
    for (long long i = 0; i < m; i++) bc_vn[i] = (v[i] << shift) | (i > 0 ? (v[i - 1] >> (64 - shift)) : 0);
    bc_un[0] = u[0] << shift;
    for (long long i = 1; i < n; i++) bc_un[i] = (u[i] << shift) | (u[i - 1] >> (64 - shift));
    bc_un[n] = u[n - 1] >> (64 - shift);
  } else {
    for (long long i = 0; i < m; i++) bc_vn[i] = v[i];
    for (long long i = 0; i < n; i++) bc_un[i] = u[i];
    bc_un[n] = 0;
  }
  unsigned long long topDigit = bc_vn[m - 1];
  unsigned long long secondDigit = bc_vn[m - 2];
  for (long long j = n - m; j >= 0; j--) {
    unsigned __int128 numer = ((unsigned __int128)bc_un[j + m] << 64) | bc_un[j + m - 1];
    unsigned long long qhat = (unsigned long long)(numer / topDigit);
    unsigned long long rhat = (unsigned long long)(numer % topDigit);
    while ((unsigned __int128)qhat * secondDigit > ((unsigned __int128)rhat << 64) + bc_un[j + m - 2]) {
      qhat--;
      unsigned long long prev = rhat;
      rhat += topDigit;
      if (rhat < prev) break;
    }
    unsigned long long borrow = 0;
    unsigned long long carry = 0;
    for (long long i = 0; i < m; i++) {
      unsigned __int128 p = (unsigned __int128)qhat * bc_vn[i] + carry;
      carry = (unsigned long long)(p >> 64);
      unsigned long long plow = (unsigned long long)p;
      unsigned long long cur = bc_un[j + i] - plow;
      unsigned long long b = (bc_un[j + i] < plow) ? 1 : 0;
      unsigned long long cur2 = cur - borrow;
      unsigned long long b2 = (cur < borrow) ? 1 : 0;
      bc_un[j + i] = cur2;
      borrow = b + b2;
    }
    unsigned long long top = bc_un[j + m];
    unsigned long long t1 = top - carry;
    unsigned long long b1 = (top < carry) ? 1 : 0;
    unsigned long long t2 = t1 - borrow;
    unsigned long long b2 = (t1 < borrow) ? 1 : 0;
    bc_un[j + m] = t2;
    quotient[j] = qhat;
    if (b1 + b2) {
      quotient[j]--;
      unsigned __int128 addCarry = 0;
      for (long long i = 0; i < m; i++) {
        unsigned __int128 sum = (unsigned __int128)bc_un[j + i] + bc_vn[i] + addCarry;
        bc_un[j + i] = (unsigned long long)sum;
        addCarry = sum >> 64;
      }
      bc_un[j + m] = (unsigned long long)((unsigned __int128)bc_un[j + m] + addCarry);
    }
  }
  if (shift) {
    for (long long i = 0; i < m; i++) remainder[i] = (bc_un[i] >> shift) | (bc_un[i + 1] << (64 - shift));
  } else {
    for (long long i = 0; i < m; i++) remainder[i] = bc_un[i];
  }
}
""".}

proc mulAdd(limbs: ptr UncheckedArray[uint64], length: int, multiplier: uint64, addend: uint64, outLength: ptr int) {.importc: "bc_mul_add", nodecl.}
proc multiply(leftSide: ptr UncheckedArray[uint64], leftLength: int, rightSide: ptr UncheckedArray[uint64], rightLength: int, product: ptr UncheckedArray[uint64]) {.importc: "bc_multiply", nodecl.}
proc divideSmall(limbs: ptr UncheckedArray[uint64], length: int, divisor: uint64): uint64 {.importc: "bc_div_small", nodecl.}
proc divideBig(dividend: ptr UncheckedArray[uint64], dividendLength: int, divisor: ptr UncheckedArray[uint64], divisorLength: int, quotient: ptr UncheckedArray[uint64], remainder: ptr UncheckedArray[uint64]) {.importc: "bc_div_mod", nodecl.}

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendUnsigned(value: uint64) =
  if value == 0:
    outputBuffer.add '0'
    return
  var digitText: array[24, char]
  var digitCount = 0
  var remain = value
  while remain > 0'u64:
    digitText[digitCount] = char(48 + int(remain mod 10))
    remain = remain div 10
    digitCount += 1
  while digitCount > 0:
    digitCount -= 1
    outputBuffer.add digitText[digitCount]

proc appendDigit(value: uint64, secondBase: uint64) =
  if secondBase <= 10:
    outputBuffer.add char(48 + int(value))
  else:
    appendUnsigned(value)

var valueLimbs: array[limbCapacity, uint64]
var chunkValues: array[chunkCapacity, uint64]
var poolArray: array[poolCapacity, uint64]
var sourceDigits: array[digitCapacity, uint32]
var poolUsed = 0
var powerTable: array[16, seq[uint64]]
var chunkBase: uint64 = 0
var chunkDigitCount = 0

proc offsetPointer(source: ptr UncheckedArray[uint64], shiftCount: int): ptr UncheckedArray[uint64] =
  result = cast[ptr UncheckedArray[uint64]](cast[uint](source) + uint(shiftCount) * 8'u)

var builtLevels = 0

proc ensurePowers(topLevel: int) =
  if builtLevels == 0:
    powerTable[0] = @[chunkBase]
    builtLevels = 1
  for levelIndex in 1 .. topLevel:
    if levelIndex < builtLevels:
      continue
    let previousLength = powerTable[levelIndex - 1].len
    var squared = newSeq[uint64](2 * previousLength)
    multiply(cast[ptr UncheckedArray[uint64]](addr powerTable[levelIndex - 1][0]), previousLength,
             cast[ptr UncheckedArray[uint64]](addr powerTable[levelIndex - 1][0]), previousLength,
             cast[ptr UncheckedArray[uint64]](addr squared[0]))
    while squared.len > 1 and squared[squared.len - 1] == 0:
      squared.setLen(squared.len - 1)
    powerTable[levelIndex] = squared
    builtLevels = levelIndex + 1

proc poolTake(count: int): ptr UncheckedArray[uint64] =
  result = cast[ptr UncheckedArray[uint64]](addr poolArray[poolUsed])
  poolUsed += count

proc convertToChunks(value: ptr UncheckedArray[uint64], valueLength: int, level: int, outChunks: ptr UncheckedArray[uint64]) =
  let chunkCount = 1 shl level
  if level == 0 or valueLength <= 3:
    var work = poolTake(max(valueLength, 1))
    for limbIndex in 0 .. valueLength - 1:
      work[limbIndex] = value[limbIndex]
    var currentLength = valueLength
    for chunkIndex in 0 .. chunkCount - 1:
      outChunks[chunkIndex] = divideSmall(work, max(currentLength, 0), chunkBase)
      while currentLength > 0 and work[currentLength - 1] == 0:
        currentLength -= 1
    return
  let halfCount = 1 shl (level - 1)
  let powerLength = powerTable[level - 1].len
  var quotient = poolTake(max(valueLength - powerLength + 1, 1))
  var remainder = poolTake(powerLength)
  var effectiveLength = valueLength
  while effectiveLength > 0 and value[effectiveLength - 1] == 0:
    effectiveLength -= 1
  var quotientLength = 0
  if effectiveLength >= powerLength:
    divideBig(value, effectiveLength, cast[ptr UncheckedArray[uint64]](addr powerTable[level - 1][0]),
              powerLength, quotient, remainder)
    quotientLength = effectiveLength - powerLength + 1
  else:
    for limbIndex in 0 .. powerLength - 1:
      remainder[limbIndex] = if limbIndex < effectiveLength: value[limbIndex] else: 0'u64
  convertToChunks(remainder, powerLength, level - 1, outChunks)
  convertToChunks(quotient, quotientLength, level - 1, offsetPointer(outChunks, halfCount))

proc trailingDigitCount(value: uint64, secondBase: uint64): int =
  var remain = value
  result = 0
  while result == 0 or remain > 0'u64:
    remain = remain div secondBase
    result += 1

proc emitChunks(topChunk: int, secondBase: uint64) =
  let topCount = trailingDigitCount(chunkValues[topChunk], secondBase)
  let totalDigits = topChunk * chunkDigitCount + topCount
  appendUnsigned(uint64(totalDigits))
  outputBuffer.add '\n'
  var firstDigit = true
  for chunkIndex in 0 .. topChunk:
    var chunkValue = chunkValues[chunkIndex]
    var produced = 0
    let limit = if chunkIndex == topChunk: topCount else: chunkDigitCount
    while produced < limit:
      let digit = chunkValue mod secondBase
      chunkValue = chunkValue div secondBase
      if not firstDigit:
        outputBuffer.add ' '
      firstDigit = false
      appendDigit(digit, secondBase)
      produced += 1
  outputBuffer.add '\n'

let caseCount = nextInt(inputData, scanPos)
let firstBase = uint64(nextInt(inputData, scanPos))
let secondBase = uint64(nextInt(inputData, scanPos))

var isPowerOfTwo = (secondBase and (secondBase - 1)) == 0
var bitWidth = 0
if isPowerOfTwo:
  var probe = secondBase
  while probe > 1'u64:
    probe = probe shr 1
    bitWidth += 1

chunkBase = 1
chunkDigitCount = 0
if not isPowerOfTwo:
  while chunkBase <= (1'u64 shl 62) div secondBase:
    chunkBase = chunkBase * secondBase
    chunkDigitCount += 1

var bitsPerChunk = 0
if not isPowerOfTwo:
  var probe = chunkBase
  while probe > 0'u64:
    probe = probe shr 1
    bitsPerChunk += 1

for caseIndex in 0 .. caseCount - 1:
  let digitCount = nextInt(inputData, scanPos)
  for digitIndex in 0 .. digitCount - 1:
    sourceDigits[digitIndex] = uint32(nextInt(inputData, scanPos))
  if firstBase == secondBase:
    var keptCount = digitCount
    while keptCount > 1 and sourceDigits[keptCount - 1] == 0'u32:
      keptCount -= 1
    appendUnsigned(uint64(keptCount))
    outputBuffer.add '\n'
    for digitIndex in 0 .. keptCount - 1:
      if digitIndex > 0:
        outputBuffer.add ' '
      appendUnsigned(uint64(sourceDigits[digitIndex]))
    outputBuffer.add '\n'
  else:
    let pairBase = firstBase * firstBase
    var limbLength = 0
    var digitIndex = digitCount - 1
    if (digitCount and 1) == 1:
      valueLimbs[0] = uint64(sourceDigits[digitIndex])
      limbLength = 1
      digitIndex -= 1
    else:
      valueLimbs[0] = uint64(sourceDigits[digitIndex]) * firstBase + uint64(sourceDigits[digitIndex - 1])
      limbLength = 1
      digitIndex -= 2
    while digitIndex >= 1:
      let highDigit = uint64(sourceDigits[digitIndex])
      let lowDigit = uint64(sourceDigits[digitIndex - 1])
      let group = highDigit * firstBase + lowDigit
      var newLength = 0
      mulAdd(cast[ptr UncheckedArray[uint64]](addr valueLimbs[0]), limbLength, pairBase, group, addr newLength)
      limbLength = newLength
      digitIndex -= 2
    while limbLength > 1 and valueLimbs[limbLength - 1] == 0:
      limbLength -= 1
    var totalBits = 64 * (limbLength - 1)
    var topLimb = valueLimbs[limbLength - 1]
    while topLimb > 0'u64:
      topLimb = topLimb shr 1
      totalBits += 1
    if isPowerOfTwo:
      appendUnsigned(uint64((totalBits + bitWidth - 1) div bitWidth))
      outputBuffer.add '\n'
      let bitDigitCount = (totalBits + bitWidth - 1) div bitWidth
      var first = true
      for groupIndex in 0 .. bitDigitCount - 1:
        let lowPosition = groupIndex * bitWidth
        let width = if totalBits - lowPosition > bitWidth: bitWidth else: totalBits - lowPosition
        let limbIndex = lowPosition shr 6
        let offset = lowPosition and 63
        var extracted = valueLimbs[limbIndex] shr offset
        if offset + width > 64:
          extracted = extracted or (valueLimbs[limbIndex + 1] shl (64 - offset))
        extracted = extracted and ((1'u64 shl width) - 1'u64)
        if not first:
          outputBuffer.add ' '
        first = false
        appendDigit(extracted, secondBase)
      outputBuffer.add '\n'
    else:
      var chunkCount = 1
      var level = 0
      let approximate = (totalBits + bitsPerChunk - 2) div (bitsPerChunk - 1) + 1
      while chunkCount < approximate:
        chunkCount = chunkCount * 2
        level += 1
      ensurePowers(level)
      poolUsed = 0
      convertToChunks(cast[ptr UncheckedArray[uint64]](addr valueLimbs[0]), limbLength, level,
                      cast[ptr UncheckedArray[uint64]](addr chunkValues[0]))
      var topChunk = chunkCount - 1
      while topChunk > 0 and chunkValues[topChunk] == 0:
        topChunk -= 1
      emitChunks(topChunk, secondBase)

stdout.write outputBuffer
outputBuffer.setLen 0

{.push checks: off.}
{.passC: "-O3".}

import math

const answerMod = 1000000007'u64
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const smallPrimeCutoff = 10201'u64
const smallPrimes = [
  2'u64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
  43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97
]

{.emit: """
typedef unsigned long long u64;
typedef unsigned __int128 u128;

static inline u64 montInv(u64 modulus) {
  u64 inverse = modulus;
  inverse *= 2ULL - modulus * inverse;
  inverse *= 2ULL - modulus * inverse;
  inverse *= 2ULL - modulus * inverse;
  inverse *= 2ULL - modulus * inverse;
  inverse *= 2ULL - modulus * inverse;
  return (u64)(0ULL - inverse);
}

static inline u64 montMul(u64 leftVal, u64 rightVal, u64 modulus, u64 inverse) {
  u128 product = (u128)leftVal * rightVal;
  u64 reduced = (u64)product * inverse;
  u64 highWord = (u64)((product + (u128)reduced * modulus) >> 64);
  return highWord >= modulus ? highWord - modulus : highWord;
}

static inline u64 gcdU64(u64 firstVal, u64 secondVal) {
  while (secondVal != 0ULL) {
    u64 remainder = firstVal % secondVal;
    firstVal = secondVal;
    secondVal = remainder;
  }
  return firstVal;
}

static u64 isPrimeFast(u64 candidate) {
  if (candidate < 2ULL) {
    return 0ULL;
  }
  static const u64 checkPrimes[12] = {
    2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL,
    17ULL, 19ULL, 23ULL, 29ULL, 31ULL, 37ULL
  };
  for (int idx = 0; idx < 12; ++idx) {
    u64 prime = checkPrimes[idx];
    if (candidate == prime) {
      return 1ULL;
    }
    if (candidate % prime == 0ULL) {
      return 0ULL;
    }
  }
  if (candidate < 1681ULL) {
    return 1ULL;
  }
  u64 oddPart = candidate - 1ULL;
  int twoPower = 0;
  while ((oddPart & 1ULL) == 0ULL) {
    oddPart >>= 1;
    ++twoPower;
  }
  u64 inverse = montInv(candidate);
  u64 montOne = (u64)(0ULL - candidate) % candidate;
  u64 montMinusOne = candidate - montOne;
  u64 montRadixSq = (u64)(((u128)montOne * montOne) % candidate);
  static const u64 bases[4] = {2ULL, 13ULL, 23ULL, 1662803ULL};
  for (int idx = 0; idx < 4; ++idx) {
    u64 base = bases[idx] % candidate;
    if (base == 0ULL) {
      continue;
    }
    u64 current = montOne;
    u64 power = montMul(base, montRadixSq, candidate, inverse);
    u64 exponent = oddPart;
    while (exponent != 0ULL) {
      if ((exponent & 1ULL) != 0ULL) {
        current = montMul(current, power, candidate, inverse);
      }
      power = montMul(power, power, candidate, inverse);
      exponent >>= 1;
    }
    if (current == montOne || current == montMinusOne) {
      continue;
    }
    int composite = 1;
    for (int step = 1; step < twoPower; ++step) {
      current = montMul(current, current, candidate, inverse);
      if (current == montMinusOne) {
        composite = 0;
        break;
      }
    }
    if (composite) {
      return 0ULL;
    }
  }
  return 1ULL;
}

static u64 fallbackTrialFactor(u64 modulus) {
  for (u64 trial = 101ULL; trial * trial <= modulus; trial += 2ULL) {
    if (modulus % trial == 0ULL) {
      return trial;
    }
  }
  return modulus;
}

static u64 brentSingle(u64 modulus) {
  if ((modulus & 1ULL) == 0ULL) {
    return 2ULL;
  }
  u64 inverse = montInv(modulus);
  u64 montOne = (u64)(0ULL - modulus) % modulus;
  for (u64 offset = 1ULL; offset <= 64ULL; ++offset) {
    u64 montOffset = (u64)(((u128)offset * montOne) % modulus);
    u64 hare = montOne;
    u64 tortoise = montOne;
    u64 saved = montOne;
    u64 accum = montOne;
    u64 factor = 1ULL;
    u64 rangeLen = 1ULL;
    u64 totalSteps = 0ULL;
    while (factor == 1ULL && totalSteps < 200000ULL) {
      tortoise = hare;
      for (u64 step = 0ULL; step < rangeLen; ++step) {
        hare = montMul(hare, hare, modulus, inverse) + montOffset;
        if (hare >= modulus) {
          hare -= modulus;
        }
      }
      u64 walked = 0ULL;
      while (walked < rangeLen && factor == 1ULL) {
        saved = hare;
        u64 chunk = rangeLen - walked;
        if (chunk > 128ULL) {
          chunk = 128ULL;
        }
        for (u64 step = 0ULL; step < chunk; ++step) {
          hare = montMul(hare, hare, modulus, inverse) + montOffset;
          if (hare >= modulus) {
            hare -= modulus;
          }
          u64 diff = tortoise > hare ? tortoise - hare : hare - tortoise;
          accum = montMul(accum, diff, modulus, inverse);
        }
        factor = gcdU64(accum, modulus);
        walked += chunk;
        totalSteps += chunk;
      }
      rangeLen <<= 1;
    }
    if (factor == modulus) {
      factor = 1ULL;
      u64 backSteps = 0ULL;
      while (factor == 1ULL && backSteps < 20000ULL) {
        saved = montMul(saved, saved, modulus, inverse) + montOffset;
        if (saved >= modulus) {
          saved -= modulus;
        }
        u64 diff = tortoise > saved ? tortoise - saved : saved - tortoise;
        factor = gcdU64(diff, modulus);
        ++backSteps;
      }
    }
    if (factor > 1ULL && factor < modulus) {
      return factor;
    }
  }
  return fallbackTrialFactor(modulus);
}

typedef struct {
  u64 modulus;
  u64 inverse;
  u64 montOffset;
  u64 tortoise;
  u64 hare;
  u64 accum;
  u64 rangeLen;
  u64 walked;
  int entryIndex;
  int searching;
} RhoSlot;

static inline void resetSlot(RhoSlot *slot, u64 modulus, int entryIndex) {
  u64 inverse = montInv(modulus);
  u64 montOne = (u64)(0ULL - modulus) % modulus;
  slot->modulus = modulus;
  slot->inverse = inverse;
  slot->montOffset = montOne;
  slot->tortoise = montOne;
  slot->hare = montOne;
  slot->accum = montOne;
  slot->rangeLen = 1ULL;
  slot->walked = 0ULL;
  slot->entryIndex = entryIndex;
  slot->searching = 0;
}

static void brentRefillFour(void *valuesPtr, void *factorsPtr, int count) {
  u64 *values = (u64 *)valuesPtr;
  u64 *factors = (u64 *)factorsPtr;
  RhoSlot slots[4];
  int nextEntry = 0;
  int activeCount = 0;
  for (int lane = 0; lane < 4 && nextEntry < count; ++lane) {
    resetSlot(&slots[lane], values[nextEntry], nextEntry);
    ++nextEntry;
    ++activeCount;
  }
  u64 guardSteps = 0ULL;
  while (activeCount == 4 && guardSteps < 200000000ULL) {
    for (int step = 0; step < 32; ++step) {
      for (int lane = 0; lane < 4; ++lane) {
        u64 modVal = slots[lane].modulus;
        u64 invVal = slots[lane].inverse;
        u64 hareVal = montMul(slots[lane].hare, slots[lane].hare, modVal, invVal) + slots[lane].montOffset;
        if (hareVal >= modVal) {
          hareVal -= modVal;
        }
        slots[lane].hare = hareVal;
        if (slots[lane].searching) {
          u64 torVal = slots[lane].tortoise;
          u64 diff = torVal > hareVal ? torVal - hareVal : hareVal - torVal;
          slots[lane].accum = montMul(slots[lane].accum, diff, modVal, invVal);
        }
      }
    }
    guardSteps += 32ULL;
    for (int lane = 0; lane < 4; ++lane) {
      slots[lane].walked += 32ULL;
      if (slots[lane].searching) {
        u64 factor = gcdU64(slots[lane].accum, slots[lane].modulus);
        if (factor > 1ULL) {
          u64 resolved = (factor < slots[lane].modulus) ? factor : brentSingle(slots[lane].modulus);
          factors[slots[lane].entryIndex] = resolved;
          if (nextEntry < count) {
            resetSlot(&slots[lane], values[nextEntry], nextEntry);
            ++nextEntry;
          } else {
            --activeCount;
            slots[lane].entryIndex = -1;
          }
          continue;
        }
        if (slots[lane].walked >= slots[lane].rangeLen) {
          slots[lane].rangeLen <<= 1;
          slots[lane].walked = 0ULL;
          slots[lane].tortoise = slots[lane].hare;
          slots[lane].searching = 0;
        }
      } else if (slots[lane].walked >= slots[lane].rangeLen) {
        slots[lane].walked = 0ULL;
        slots[lane].searching = 1;
      }
    }
  }
  for (int lane = 0; lane < 4; ++lane) {
    if (slots[lane].entryIndex >= 0 && factors[slots[lane].entryIndex] == 0ULL) {
      factors[slots[lane].entryIndex] = brentSingle(slots[lane].modulus);
    }
  }
  while (nextEntry < count) {
    factors[nextEntry] = brentSingle(values[nextEntry]);
    ++nextEntry;
  }
}
""".}

proc isPrimeFast(candidate: uint64): uint64 {.importc: "isPrimeFast", nodecl.}
proc brentSingle(modulus: uint64): uint64 {.importc: "brentSingle", nodecl.}
proc brentRefillFour(valuesPtr, factorsPtr: pointer, count: cint) {.importc: "brentRefillFour", nodecl.}

proc readAllInput(): string =
  result = ""
  var lineText = ""
  while readLine(stdin, lineText):
    result.add(lineText)
    result.add('\n')

proc nextUInt64(inputData: string, scanPos: var int): uint64 =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0'u64
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10'u64 + uint64(int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  return parsedValue

proc exactSqrt(value: uint64): uint64 {.inline.} =
  var root = uint64(sqrt(float64(value)))
  while (root + 1'u64) * (root + 1'u64) <= value:
    inc(root)
  while root * root > value:
    dec(root)
  return root

proc reduceSquare(value: uint64): uint64 {.inline.} =
  result = value
  while true:
    let root = exactSqrt(result)
    if root * root == result:
      result = root
    else:
      break

proc factorPair(firstVal, secondVal: uint64): uint64 =
  var stack: array[32, uint64]
  var primes: array[32, uint64]
  var stackTop = 0
  var primeCount = 0
  stack[stackTop] = firstVal
  inc(stackTop)
  stack[stackTop] = secondVal
  inc(stackTop)
  while stackTop > 0:
    dec(stackTop)
    var current = stack[stackTop]
    if current <= 1'u64:
      continue
    current = reduceSquare(current)
    if current < smallPrimeCutoff or isPrimeFast(current) != 0'u64:
      primes[primeCount] = current
      inc(primeCount)
      continue
    let divisor = brentSingle(current)
    stack[stackTop] = divisor
    inc(stackTop)
    stack[stackTop] = current div divisor
    inc(stackTop)
  result = 1'u64
  for idx in 0 ..< primeCount:
    let primeVal = primes[idx]
    var duplicate = false
    for prevIdx in 0 ..< idx:
      if primes[prevIdx] == primeVal:
        duplicate = true
        break
    if not duplicate:
      result = (result * ((primeVal + 1'u64) mod answerMod)) mod answerMod

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(nextUInt64(inputData, scanPos))
  var answers = newSeq[uint64](testCount)
  var pendingIndex = newSeq[int](testCount)
  var pendingValue = newSeq[uint64](testCount)
  var pendingBase = newSeq[uint64](testCount)
  var pendingCount = 0
  for caseIdx in 0 ..< testCount:
    var remaining = nextUInt64(inputData, scanPos)
    var partial = 1'u64
    for prime in smallPrimes:
      if prime * prime > remaining:
        break
      if (remaining mod prime) == 0'u64:
        partial = (partial * (prime + 1'u64)) mod answerMod
        remaining = remaining div prime
        while (remaining mod prime) == 0'u64:
          remaining = remaining div prime
    if remaining == 1'u64:
      answers[caseIdx] = partial
      continue
    remaining = reduceSquare(remaining)
    if remaining < smallPrimeCutoff or isPrimeFast(remaining) != 0'u64:
      answers[caseIdx] = (partial * ((remaining + 1'u64) mod answerMod)) mod answerMod
      continue
    pendingIndex[pendingCount] = caseIdx
    pendingValue[pendingCount] = remaining
    pendingBase[pendingCount] = partial
    inc(pendingCount)
  if pendingCount > 0:
    var splitFactors = newSeq[uint64](pendingCount)
    brentRefillFour(addr pendingValue[0], addr splitFactors[0], cint(pendingCount))
    for itemIdx in 0 ..< pendingCount:
      let targetVal = pendingValue[itemIdx]
      let divisor = splitFactors[itemIdx]
      let quotient = targetVal div divisor
      var combined = pendingBase[itemIdx]
      if (divisor < smallPrimeCutoff or isPrimeFast(divisor) != 0'u64) and
         (quotient < smallPrimeCutoff or isPrimeFast(quotient) != 0'u64):
        combined = (combined * ((divisor + 1'u64) mod answerMod)) mod answerMod
        if quotient != divisor:
          combined = (combined * ((quotient + 1'u64) mod answerMod)) mod answerMod
        answers[pendingIndex[itemIdx]] = combined
      else:
        answers[pendingIndex[itemIdx]] = (combined * factorPair(divisor, quotient)) mod answerMod
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIdx in 0 ..< testCount:
    outputBuffer.add($answers[caseIdx])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()

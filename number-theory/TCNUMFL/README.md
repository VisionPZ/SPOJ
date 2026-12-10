# TCNUMFL — Simple Numbers with Fractions Conversion (SPOJ)

<https://www.spoj.com/problems/TCNUMFL/>

## Problem

Convert a number written in base r, with digits before and after a comma, into base s with exactly l fractional digits and no rounding.

Input starts with N ≤ 1000. Each following line gives n r s l. Digits run from 0 to Z, r and s are at most 36, l is at most 1000, and n is below 36^1000 + 1. Output one converted number per line.

| Item | Bound |
|---|---|
| Cases N | at most 1000 |
| Digits in n | at most about 1000 |
| Bases r and s | at most 36 |
| Fractional digits l | at most 1000 |
| Judge limit | 2.5 s, 1536 MB |

Large digit counts require multi-limb arithmetic.

The sample case:

```
10
500,1 6 31 3
3866,DJ 22 27 1
EH75,L3 24 4 3
A73C,10B 13 27 2
6C6J,E483 22 6 2
JA,L 30 5 4
6,5A 20 31 2
1,C5 14 7 1
HD,6K 26 9 2
1001,011 2 10 3
```

```
5P,555
1M8H,H
301223231,320
14MB,25
1255211,35
4310,3222
6,8G
1,6
555,23
9,375
```

## Idea

Group digits into limbs, like carrying in column arithmetic on paper. Each limb holds j input digits in base r^j; each output chunk holds k digits in base s^k.

The program stores the integer in limbs and repeatedly divides by s^k. The fraction stays a numerator over r^F. Multiplying that numerator by s^k exposes the next k digits. Every limb operation handles many digits at once. Per-digit arithmetic would repeat far more divisions.

Block sizes make thousand-digit conversions cheap.

## Why It Works

1. Reading j input digits into one base-r^j limb preserves the value exactly.
2. Dividing the integer by s^k yields k base-s digits as the remainder.
3. The fraction numerator P over r^F gives chunk floor(P × s^k / r^F).
4. Multiplying P by s^k and clearing the upper limb extracts that chunk.
5. Each chunk takes a floor, so the final digits truncate rather than round.

The conversion terms:

| Term | Meaning |
|---|---|
| `sourceBlock.base` | r^j, the limb base of the input |
| `targetBlock.base` | s^k, one output chunk |
| `divideSmall` | one limb pass that returns a chunk |
| `numerator` | fixed-point fraction over r^F |

The magic divisor removes expensive division from every limb step.

A worked example:

```
input number 1001,011 in base 2 -> base 10 with 3 fractional digits
integer part: 1001(2) = 9
fraction numerator = 3, denominator = 2^3 = 8
step 1: 3 * 10 = 30, digit 30 // 8 = 3, remainder 6
step 2: 6 * 10 = 60, digit 60 // 8 = 7, remainder 4
step 3: 4 * 10 = 40, digit 40 // 8 = 5, remainder 0
result: 9,375

```

The trace reproduces the last sample line exactly.

## Code

**Block sizes and fast division.** One block packs digits; one magic number divides quickly.

```cpp
static BlockSpec chooseBlock(uint32_t radix) {
  uint64_t value = 1;
  uint32_t width = 0;
  while (value * radix <= blockCeiling) {
    value *= radix;
    width += 1;
  }
  BlockSpec result;
  result.base = value;
  result.width = width;
  return result;
}

static FastDivisor makeDivisor(uint64_t divisor) {
  FastDivisor result;
  result.divisor = divisor;
  result.powerOfTwo = (divisor & (divisor - 1)) == 0;
  if (result.powerOfTwo) {
    result.shift = 0;
    uint64_t probe = divisor;
    while (probe > 1) {
      result.shift += 1;
      probe >>= 1;
    }
    result.magic = 0;
  } else {
    result.shift = 0;
    result.magic = UINT64_MAX / divisor + 1;
  }
  return result;
}

static uint64_t divideWithRemainder(uint64_t value, const FastDivisor& helper,
                                    uint64_t& remainder) {
  uint64_t quotient = 0;
  if (helper.powerOfTwo) {
    quotient = value >> helper.shift;
    remainder = value & (helper.divisor - 1);
    return quotient;
  }
  quotient = static_cast<uint64_t>((WideValue(value) * helper.magic) >> 64);
  uint64_t product = quotient * helper.divisor;
  if (product > value) {
    quotient -= 1;
    product -= helper.divisor;
  }
  remainder = value - product;
  if (remainder >= helper.divisor) {
    quotient += 1;
    remainder -= helper.divisor;
  }
  return quotient;
}
```

`chooseBlock` stops before the product exceeds `blockCeiling`. `makeDivisor` handles powers of two by shifting. `divideWithRemainder` corrects a multiply-high estimate by at most one step.

**Integer conversion.** The program builds limbs, then emits chunks from most significant to least.

```cpp
static string convertInteger(const string& integerPart, uint32_t sourceRadix,
                             uint32_t targetRadix, const BlockSpec& sourceBlock,
                             const BlockSpec& targetBlock) {
  FastDivisor sourceDivisor = makeDivisor(sourceBlock.base);
  FastDivisor targetDivisor = makeDivisor(targetBlock.base);
  vector<uint64_t> limbs(1, 0);
  uint64_t partition = 0;
  for (size_t index = 0; index < integerPart.size(); ++index) {
    uint64_t digit = static_cast<uint64_t>(symbolValue(integerPart[index]));
    uint64_t carry = digit;
    for (size_t limbIndex = 0; limbIndex < limbs.size(); ++limbIndex) {
      uint64_t current = limbs[limbIndex] * sourceRadix + carry;
      carry = divideWithRemainder(current, sourceDivisor, partition);
      limbs[limbIndex] = partition;
    }
    while (carry > 0) {
      limbs.push_back(carry);
      carry = 0;
    }
  }
  while (limbs.size() > 1 && limbs.back() == 0) limbs.pop_back();

  vector<uint64_t> chunks;
  if (!isZero(limbs)) {
    vector<uint64_t> work = limbs;
    while (!isZero(work)) {
      chunks.push_back(divideSmall(work, targetDivisor, sourceBlock.base));
    }
  }

  string result;
  if (chunks.empty()) {
    result.push_back('0');
    return result;
  }
  int digits[64];
  size_t highest = chunks.size() - 1;
  uint64_t value = chunks[highest];
  for (uint32_t position = 0; position < targetBlock.width; ++position) {
    digits[position] = static_cast<int>(value % targetRadix);
    value /= targetRadix;
  }
  int start = static_cast<int>(targetBlock.width) - 1;
  while (start > 0 && digits[start] == 0) --start;
  for (int position = start; position >= 0; --position) {
    result.push_back(digitSymbols[digits[position]]);
  }
  for (size_t chunkIndex = highest; chunkIndex > 0; --chunkIndex) {
    value = chunks[chunkIndex - 1];
    for (uint32_t position = 0; position < targetBlock.width; ++position) {
      digits[position] = static_cast<int>(value % targetRadix);
      value /= targetRadix;
    }
    for (int position = static_cast<int>(targetBlock.width) - 1; position >= 0; --position) {
      result.push_back(digitSymbols[digits[position]]);
    }
  }
  return result;
}
```

`divideSmall` returns one remainder per pass. The first chunk drops leading zeros. Later chunks print all `targetBlock.width` digits.

**Fraction conversion.** A fixed-point numerator produces k digits per multiplication.

```cpp
static string convertFraction(const string& fractionPart, uint32_t sourceRadix,
                              uint32_t targetRadix, int targetDigits,
                              const BlockSpec& sourceBlock,
                              const BlockSpec& targetBlock) {
  FastDivisor sourceDivisor = makeDivisor(sourceBlock.base);
  int count = static_cast<int>(fractionPart.size());
  int limbCount = (count + static_cast<int>(sourceBlock.width) - 1) /
                  static_cast<int>(sourceBlock.width);
  vector<uint64_t> numerator(static_cast<size_t>(limbCount) + 2, 0);
  for (int index = 0; index < count; ++index) {
    int digit = symbolValue(fractionPart[index]);
    int limbIndex = limbCount - 1 - index / static_cast<int>(sourceBlock.width);
    int shift = static_cast<int>(sourceBlock.width) - 1 -
                index % static_cast<int>(sourceBlock.width);
    uint64_t place = 1;
    for (int step = 0; step < shift; ++step) place *= sourceRadix;
    numerator[static_cast<size_t>(limbIndex)] += static_cast<uint64_t>(digit) * place;
  }

  string result;
  result.reserve(static_cast<size_t>(targetDigits));
  int digits[64];
  while (static_cast<int>(result.size()) < targetDigits) {
    multiplySmall(numerator, targetBlock.base, sourceDivisor);
    uint64_t chunk = numerator[static_cast<size_t>(limbCount)];
    if (static_cast<size_t>(limbCount) + 1 < numerator.size()) {
      chunk += numerator[static_cast<size_t>(limbCount) + 1] * sourceBlock.base;
      numerator[static_cast<size_t>(limbCount) + 1] = 0;
    }
    numerator[static_cast<size_t>(limbCount)] = 0;
    uint64_t value = chunk;
    for (uint32_t position = 0; position < targetBlock.width; ++position) {
      digits[position] = static_cast<int>(value % targetRadix);
      value /= targetRadix;
    }
    int wanted = targetDigits - static_cast<int>(result.size());
    if (wanted > static_cast<int>(targetBlock.width)) wanted = static_cast<int>(targetBlock.width);
    for (int position = static_cast<int>(targetBlock.width) - 1;
         position >= static_cast<int>(targetBlock.width) - wanted; --position) {
      result.push_back(digitSymbols[digits[position]]);
    }
  }
  return result;
}
```

`numerator` starts as the fraction scaled by r^F. `multiplySmall` applies `targetBlock.base`. The upper limbs hold the next chunk, which the program clears after use.

**Driver.** The program reads all cases into one output buffer.

```cpp
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);

  string outputBuffer;
  int caseCount = 0;
  cin >> caseCount;
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    string numberText;
    uint32_t sourceRadix = 0;
    uint32_t targetRadix = 0;
    int targetDigits = 0;
    cin >> numberText >> sourceRadix >> targetRadix >> targetDigits;
    size_t comma = numberText.find(',');
    string integerPart;
    string fractionPart;
    if (comma == string::npos) {
      integerPart = numberText;
    } else {
      integerPart = numberText.substr(0, comma);
      fractionPart = numberText.substr(comma + 1);
    }
    BlockSpec sourceBlock = chooseBlock(sourceRadix);
    BlockSpec targetBlock = chooseBlock(targetRadix);
    string integerDigits = convertInteger(integerPart, sourceRadix, targetRadix,
                                           sourceBlock, targetBlock);
    string fractionDigits = convertFraction(fractionPart, sourceRadix, targetRadix,
                                             targetDigits, sourceBlock, targetBlock);
    outputBuffer += integerDigits;
    outputBuffer.push_back(',');
    outputBuffer += fractionDigits;
```

`ios::sync_with_stdio(false)` and `cin.tie(nullptr)` speed input. Splitting at the comma handles a missing fraction. `flushBlockBytes` bounds the buffer size.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Integer parse | O(D / j) limb updates | D / j limbs |
| Integer output | O((D / k) × D / j) | one chunk array |
| Fraction output | O((l / k) × F / j) | F / j limbs plus two |
| Output | one write per block | 256 KiB |

Grouping k digits per division removes a factor of k from the output loops.

| Measure | Big O |
|---|---|
| Time per case | O((D / k)(D / j) + (l / k)(F / j)) |
| Space per case | O(D / j + F / j) |

Single-digit big arithmetic would multiply these costs by roughly j × k.

# PZZAPGON — Pizza and pigeons (SPOJ)

<https://www.spoj.com/problems/PZZAPGON/>

## Problem

A courier starts at the shop on grid point (0,0). Each of the N input lines is one leg of the trip and lists moves as a count followed by a compass letter, for example `2N 4W 3S 2E`. After the last delivery a pigeon flies in a straight line from the courier back to the shop. Print the length of that line, rounded up to a whole number.

The first line holds N. Each of the next N lines holds one or more moves. A count is a non-negative decimal integer and the statement gives no upper bound. Output one integer: the smallest whole number that is at least the Euclidean distance from the final point to the origin.

| item | bound |
|---|---|
| legs N | fewer than 100 |
| moves per line | one or more |
| move count | non-negative decimal integer, no stated cap |
| direction letters | N, S, E, W |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
3
4W 4N
3E 5S
2W 4N
```

Sample output:

```
5
```

The legs net three steps west and three steps north. The squared distance is 18, and the smallest square at or above 18 is 25, so the pigeon flies 5 units.

## Idea

Add the moves on each axis with their signs. The final address is the pair of net displacements, west against east and south against north. The pigeon covers the diagonal from that address to the shop, so the answer is the ceiling of the square root of the two squared displacements added together.

Every value is kept as a base-2^64 big integer: `Limbs` is an array of 64-bit words with schoolbook add, subtract and multiply. The square root is a search for the largest whole number whose square does not exceed the target, followed by one check that adds the missing unit. No floating point step appears, because a double holds 53 bits and answers `x` instead of `x + 1` for a point such as (10^16, 1).

Cost line: one pass over the input, then a bounded number of big-integer operations for the root.

## Why It Works

1. A move changes one coordinate by its count with a sign, so the four running totals describe the whole trip.
2. Net displacement is north minus south and east minus west; the order of the legs does not change the sum.
3. The straight flight is the hypotenuse, so its length is the square root of `dx * dx + dy * dy`.
4. The ceiling is the smallest whole number `r` with `r * r` at least the target `S`.
5. The search keeps `low` with `low * low <= S` and `high` with `high * high > S`, halves the gap until it closes, and `low` is then the floor.
6. The last check lifts the floor by one when its square is short of `S`, which is the ceiling.
7. Words are counted at run time, so a 38-digit count or a 1000-digit count stays exact; only memory limits the size.

| name | role |
|---|---|
| `Limbs` | one arbitrary-precision non-negative integer, little-endian 64-bit words |
| `Wide` | 128-bit scratch value for one word product plus carry |
| `northTotal`, `southTotal`, `eastTotal`, `westTotal` | sums of the counts on each direction |
| `northDistance`, `eastDistance` | absolute differences of those sums |
| `squaredDistance` | sum of the two squared distances |
| `distance` | ceiling square root, the printed answer |
| `floorSquareRoot` | largest whole number whose square does not exceed a target |

Worked example. The sample legs give west 4 + 2 = 6, east 3, north 4 + 4 = 8 and south 5. Net displacement is 3 west and 3 north, so `squaredDistance` is 18. `floorSquareRoot` returns 4 because 16 is at most 18 and 25 is above it. The final check sees 16 below 18 and raises the answer to 5.

## Code

**Storage and comparison.** `Limbs` holds little-endian 64-bit words and `Wide` holds one 128-bit product. `trim` drops high zero words and `compare` orders two values.

```cpp
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

using Limbs = std::vector<std::uint64_t>;
using Wide = unsigned __int128;

static void trim(Limbs &value) {
  while (!value.empty() && value.back() == 0) value.pop_back();
}

static int compare(const Limbs &left, const Limbs &right) {
  if (left.size() != right.size()) return left.size() < right.size() ? -1 : 1;
  for (std::size_t index = left.size(); index-- > 0;) {
    if (left[index] != right[index]) return left[index] < right[index] ? -1 : 1;
  }
  return 0;
}
```

**Addition and subtraction.** A carry or a borrow crosses one word at a time inside the 128-bit scratch value.

```cpp
static Limbs addNumbers(const Limbs &left, const Limbs &right) {
  std::size_t size = left.size() > right.size() ? left.size() : right.size();
  Limbs result(size + 1, 0);
  Wide carry = 0;
  for (std::size_t index = 0; index < size; index++) {
    Wide current = carry;
    if (index < left.size()) current += left[index];
    if (index < right.size()) current += right[index];
    result[index] = (std::uint64_t)current;
    carry = current >> 64;
  }
  result[size] = (std::uint64_t)carry;
  trim(result);
  return result;
}

static void subtractFrom(Limbs &left, const Limbs &right) {
  std::uint64_t borrow = 0;
  for (std::size_t index = 0; index < left.size(); index++) {
    std::uint64_t subtrahend = index < right.size() ? right[index] : 0;
    Wide current = (Wide)left[index] - (Wide)subtrahend - borrow;
    left[index] = (std::uint64_t)current;
    borrow = (current >> 64) != 0 ? 1 : 0;
  }
  trim(left);
}
```

**Multiplication.** `multiplyNumbers` is schoolbook long multiplication over words; the carry from each row runs up the result.

```cpp
static Limbs multiplyNumbers(const Limbs &left, const Limbs &right) {
  if (left.empty() || right.empty()) return Limbs();
  Limbs result(left.size() + right.size(), 0);
  for (std::size_t outer = 0; outer < left.size(); outer++) {
    Wide carry = 0;
    for (std::size_t inner = 0; inner < right.size(); inner++) {
      Wide current = (Wide)result[outer + inner]
                   + (Wide)left[outer] * (Wide)right[inner]
                   + carry;
      result[outer + inner] = (std::uint64_t)current;
      carry = current >> 64;
    }
    std::size_t position = outer + right.size();
    while (carry != 0) {
      Wide current = (Wide)result[position] + carry;
      result[position] = (std::uint64_t)current;
      carry = current >> 64;
      position++;
    }
  }
  trim(result);
  return result;
}
```

**Small steps.** A digit run is built by multiplying the value by ten and adding one digit; `shiftRightOne` halves a value for the root search.

```cpp
static void multiplySmall(Limbs &value, std::uint64_t factor) {
  Wide carry = 0;
  for (std::size_t index = 0; index < value.size(); index++) {
    Wide current = (Wide)value[index] * factor + carry;
    value[index] = (std::uint64_t)current;
    carry = current >> 64;
  }
  if (carry != 0) value.push_back((std::uint64_t)carry);
}

static void addSmall(Limbs &value, std::uint64_t increment) {
  Wide carry = increment;
  for (std::size_t index = 0; index < value.size() && carry != 0; index++) {
    Wide current = (Wide)value[index] + carry;
    value[index] = (std::uint64_t)current;
    carry = current >> 64;
  }
  if (carry != 0) value.push_back((std::uint64_t)carry);
}

static void shiftRightOne(Limbs &value) {
  std::uint64_t carry = 0;
  for (std::size_t index = value.size(); index-- > 0;) {
    std::uint64_t next = value[index] & 1;
    value[index] = (value[index] >> 1) | (carry << 63);
    carry = next;
  }
  trim(value);
}
```

**Parsing and the difference of totals.** `parseNumber` folds a digit run into a `Limbs` value, and `absoluteDifference` returns the larger total minus the smaller one.

```cpp
static Limbs parseNumber(const char *data, std::size_t begin, std::size_t end) {
  Limbs value;
  for (std::size_t position = begin; position < end; position++) {
    multiplySmall(value, 10);
    addSmall(value, (std::uint64_t)(data[position] - '0'));
  }
  return value;
}

static Limbs absoluteDifference(const Limbs &left, const Limbs &right) {
  if (compare(left, right) >= 0) {
    Limbs result = left;
    subtractFrom(result, right);
    return result;
  }
  Limbs result = right;
  subtractFrom(result, left);
  return result;
}
```

**Floor square root.** The gap between `low` and `high` halves each round, and a square test decides which half keeps the answer.

```cpp
static Limbs floorSquareRoot(const Limbs &value) {
  if (value.empty()) return Limbs();
  Limbs low;
  Limbs high = value;
  for (;;) {
    Limbs gap = high;
    subtractFrom(gap, low);
    if (gap.size() <= 1 && (gap.empty() || gap[0] <= 1)) break;
    Limbs middle = addNumbers(low, high);
    shiftRightOne(middle);
    Limbs square = multiplyNumbers(middle, middle);
    if (compare(square, value) <= 0) {
      low = middle;
    } else {
      high = middle;
    }
  }
  Limbs square = multiplyNumbers(high, high);
  if (compare(square, value) <= 0) return high;
  return low;
}
```

**Reading the stream.** The whole of standard input lands in one growing buffer, and the first integer, the leg count, is skipped.

```cpp
int main() {
  std::size_t capacity = 1u << 16;
  std::size_t length = 0;
  char *data = (char *)std::malloc(capacity);
  if (data == nullptr) return 0;
  for (;;) {
    if (length == capacity) {
      capacity *= 2;
      char *grown = (char *)std::realloc(data, capacity);
      if (grown == nullptr) {
        std::free(data);
        return 0;
      }
      data = grown;
    }
    std::size_t received = std::fread(data + length, 1, capacity - length, stdin);
    if (received == 0) break;
    length += received;
  }

  std::size_t position = 0;
  while (position < length && !isDigit(data[position])) position++;
  while (position < length && isDigit(data[position])) position++;

  Limbs northTotal;
  Limbs southTotal;
  Limbs eastTotal;
  Limbs westTotal;
```

**Character tests and decimal output.** `isDigit` and `isDirection` mark token ends, and `writeNumber` divides by ten until the value is empty, then prints the digits in reverse.

```cpp
static bool isDigit(char symbol) {
  return symbol >= '0' && symbol <= '9';
}

static bool isDirection(char symbol) {
  return symbol == 'N' || symbol == 'S' || symbol == 'E' || symbol == 'W';
}

static void writeNumber(Limbs value) {
  if (value.empty()) {
    std::fputc('0', stdout);
    std::fputc('\n', stdout);
    return;
  }
  std::vector<char> digits;
  while (!value.empty()) {
    std::uint64_t remainder = 0;
    for (std::size_t index = value.size(); index-- > 0;) {
      Wide current = ((Wide)remainder << 64) | value[index];
      value[index] = (std::uint64_t)(current / 10);
      remainder = (std::uint64_t)(current % 10);
    }
    digits.push_back((char)('0' + (int)remainder));
    trim(value);
  }
  for (std::size_t index = digits.size(); index-- > 0;) std::fputc(digits[index], stdout);
  std::fputc('\n', stdout);
}
```

**Scanning moves and printing.** Each count joins one of the four totals, line breaks and spare spaces are skipped, and `writeNumber` emits the answer in decimal.

```cpp
  while (position < length) {
    while (position < length && !isDigit(data[position])) position++;
    if (position >= length) break;
    std::size_t digitStart = position;
    while (position < length && isDigit(data[position])) position++;
    Limbs stepCount = parseNumber(data, digitStart, position);
    while (position < length && !isDirection(data[position])) position++;
    if (position >= length) break;
    char direction = data[position];
    position++;
    if (direction == 'N') {
      northTotal = addNumbers(northTotal, stepCount);
    } else if (direction == 'S') {
      southTotal = addNumbers(southTotal, stepCount);
    } else if (direction == 'E') {
      eastTotal = addNumbers(eastTotal, stepCount);
    } else {
      westTotal = addNumbers(westTotal, stepCount);
    }
  }

  Limbs northDistance = absoluteDifference(northTotal, southTotal);
  Limbs eastDistance = absoluteDifference(eastTotal, westTotal);

  Limbs squaredDistance = multiplyNumbers(northDistance, northDistance);
  Limbs eastSquared = multiplyNumbers(eastDistance, eastDistance);
  squaredDistance = addNumbers(squaredDistance, eastSquared);

  Limbs distance = floorSquareRoot(squaredDistance);
  Limbs rootSquared = multiplyNumbers(distance, distance);
  if (compare(rootSquared, squaredDistance) < 0) addSmall(distance, 1);

  writeNumber(distance);
  std::free(data);
  return 0;
}
```

## Complexity

Let B be the number of input bytes, T the number of move tokens and L the word count of the largest value. A move token costs O(L) for parsing and one addition. Squaring costs O(L^2) and the root search runs O(L) squarings, so the root step costs O(L^3). For counts inside one 64-bit word, L is at most 2 and every step is constant.

| phase | time | space |
|---|---|---|
| input read | one pass over B bytes | one buffer of B bytes |
| move scan | O(T * L) | four values of L words |
| squaring and root | O(L^3) | O(L) scratch values |

| measure | Big O |
|---|---|
| time | O(B + T * L + L^3) |
| space | O(B + L) |

Walking one grid unit per step would cost time proportional to the total step count, which the input does not bound. This method never walks; it adds counts and takes one exact root.

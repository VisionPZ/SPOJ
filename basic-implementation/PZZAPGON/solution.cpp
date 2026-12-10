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

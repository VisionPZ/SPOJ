#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

typedef unsigned int digit;
static const digit base = 1000000000;
static const int digitWidth = 9;

struct BigInt {
  std::vector<digit> parts;
  BigInt() : parts(1, 0) {}
  BigInt(unsigned long long value) {
    parts.reserve(3);
    while (value > 0) {
      parts.push_back(static_cast<digit>(value % base));
      value /= base;
    }
    if (parts.empty()) parts.push_back(0);
  }
  bool isZero() const {
    return parts.size() == 1 && parts[0] == 0;
  }
  BigInt multiply(const BigInt &other) const {
    size_t na = parts.size(), nb = other.parts.size();
    std::vector<unsigned long long> temp(na + nb, 0);
    for (size_t i = 0; i < na; i++) {
      unsigned long long carry = 0;
      digit aVal = parts[i];
      for (size_t j = 0; j < nb; j++) {
        unsigned long long prod = temp[i + j] + static_cast<unsigned long long>(aVal) * other.parts[j] + carry;
        temp[i + j] = prod % base;
        carry = prod / base;
      }
      if (carry > 0) {
        temp[i + nb] += carry;
      }
    }
    while (temp.size() > 1 && temp.back() == 0) temp.pop_back();
    BigInt result;
    result.parts.resize(temp.size());
    for (size_t i = 0; i < temp.size(); i++) result.parts[i] = static_cast<digit>(temp[i]);
    return result;
  }
  BigInt powerSmall(int exp) const {
    BigInt result(1);
    BigInt baseVal = *this;
    while (exp > 0) {
      if (exp & 1) result = result.multiply(baseVal);
      baseVal = baseVal.multiply(baseVal);
      exp >>= 1;
    }
    return result;
  }
  std::string toString() const {
    std::string result;
    for (int i = static_cast<int>(parts.size()) - 1; i >= 0; i--) {
      char buf[12];
      if (i == static_cast<int>(parts.size()) - 1) {
        std::snprintf(buf, sizeof(buf), "%u", parts[i]);
      } else {
        std::snprintf(buf, sizeof(buf), "%09u", parts[i]);
      }
      result.append(buf);
    }
    return result;
  }
};

static const int flushBlockBytes = 1 << 17;

static std::string readAll() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static int nextInt(const std::string &s, size_t &pos) {
  while (pos < s.size() && (s[pos] < '0' || s[pos] > '9') && s[pos] != '-') pos++;
  if (pos >= s.size()) return -1;
  int sign = 1;
  if (s[pos] == '-') { sign = -1; pos++; }
  int value = 0;
  while (pos < s.size() && s[pos] >= '0' && s[pos] <= '9') {
    value = value * 10 + (s[pos] - '0');
    pos++;
  }
  return value * sign;
}

static void flushOut(std::string &buf) {
  if (!buf.empty()) {
    std::fwrite(buf.data(), 1, buf.size(), stdout);
    buf.clear();
  }
}

static void appendBigInt(std::string &buf, const BigInt &value) {
  std::string s = value.toString();
  buf.append(s);
  buf.push_back('\n');
  if (static_cast<int>(buf.size()) >= flushBlockBytes) {
    flushOut(buf);
  }
}

int main() {
  std::string inputData = readAll();
  size_t scanPos = 0;
  std::string outBuf;
  outBuf.reserve(flushBlockBytes + 128);
  while (true) {
    int n = nextInt(inputData, scanPos);
    int d = nextInt(inputData, scanPos);
    if (n < 0 || d < 0) break;
    if (n == 0 && d == 0) break;
    if (d == 0) {
      appendBigInt(outBuf, BigInt(1));
    } else {
      BigInt baseVal(static_cast<unsigned long long>(n));
      BigInt result = baseVal.powerSmall(d);
      appendBigInt(outBuf, result);
    }
  }
  flushOut(outBuf);
  return 0;
}
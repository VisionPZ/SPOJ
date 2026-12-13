#include <cstdio>
#include <vector>

class Reader {
 public:
  Reader() : buffer(1 << 20), position(0), length(0) {}

  bool readInt(long long& value) {
    int symbol = next();
    while (symbol == ' ' || symbol == '\n' || symbol == '\r' || symbol == '\t') {
      symbol = next();
    }
    if (symbol == eof) return false;
    bool negative = false;
    if (symbol == '-') {
      negative = true;
      symbol = next();
    }
    long long result = 0;
    while (symbol >= '0' && symbol <= '9') {
      result = result * 10 + (symbol - '0');
      symbol = next();
    }
    value = negative ? -result : result;
    return true;
  }

 private:
  static constexpr int eof = -1;

  int next() {
    if (position == length) {
      length = static_cast<int>(std::fread(buffer.data(), 1, buffer.size(), stdin));
      position = 0;
      if (length == 0) return eof;
    }
    return buffer[position++];
  }

  std::vector<char> buffer;
  int position;
  int length;
};

struct PrefixCounter {
  void reset(std::size_t expected) {
    std::size_t capacity = 16;
    while (capacity < expected * 2) capacity <<= 1;
    keys.assign(capacity, 0);
    counts.assign(capacity, 0);
    mask = capacity - 1;
  }

  long long& slot(long long key) {
    std::size_t index = hash_of(key) & mask;
    while (counts[index] != 0 && keys[index] != key) index = (index + 1) & mask;
    if (counts[index] == 0) keys[index] = key;
    return counts[index];
  }

  long long get(long long key) const {
    std::size_t index = hash_of(key) & mask;
    while (counts[index] != 0) {
      if (keys[index] == key) return counts[index];
      index = (index + 1) & mask;
    }
    return 0;
  }

  static std::size_t hash_of(long long value) {
    unsigned long long bits = static_cast<unsigned long long>(value);
    bits += 0x9e3779b97f4a7c15ULL;
    bits = (bits ^ (bits >> 30)) * 0xbf58476d1ce4e5b9ULL;
    bits = (bits ^ (bits >> 27)) * 0x94d049bb133111ebULL;
    bits ^= bits >> 31;
    return static_cast<std::size_t>(bits);
  }

  std::vector<long long> keys;
  std::vector<long long> counts;
  std::size_t mask = 0;
};

int main() {
  Reader reader;
  long long caseCount;
  if (!reader.readInt(caseCount)) return 0;
  PrefixCounter counter;
  while (caseCount-- > 0) {
    long long length;
    if (!reader.readInt(length)) return 0;
    counter.reset(static_cast<std::size_t>(length) + 2);
    counter.slot(0) = 1;
    long long prefix = 0;
    long long answer = 0;
    for (long long index = 0; index < length; index++) {
      long long value;
      if (!reader.readInt(value)) return 0;
      prefix += value;
      answer += counter.get(prefix - 47);
      counter.slot(prefix) += 1;
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}

#include <cstdint>
#include <cstdio>
#include <queue>
#include <string_view>
#include <utility>
#include <vector>

namespace {

bool isSpace(char c) {
  return c == ' ' || c == '\n' || c == '\r' || c == '\t';
}

int letterCode(char c) {
  if (c >= 'A' && c <= 'Z') return c - 'A' + 1;
  return c - 'a' + 27;
}

const char* skipSpace(const char* position, const char* end) {
  while (position < end && isSpace(*position)) ++position;
  return position;
}

int readInt(const char*& position, const char* end) {
  position = skipSpace(position, end);
  int value = 0;
  while (position < end && *position >= '0' && *position <= '9') {
    value = value * 10 + (*position - '0');
    ++position;
  }
  return value;
}

uint64_t mixKey(uint64_t key) {
  key += 0x9e3779b97f4a7c15ULL;
  key = (key ^ (key >> 30)) * 0xbf58476d1ce4e5b9ULL;
  key = (key ^ (key >> 27)) * 0x94d049bb133111ebULL;
  return key ^ (key >> 31);
}

struct NameTable {
  std::vector<uint64_t> keys;
  std::vector<int> values;
  uint64_t mask = 0;
  size_t count = 0;

  void init(size_t capacity) {
    size_t size = 16;
    while (size < capacity * 2) size <<= 1;
    keys.assign(size, 0);
    values.assign(size, -1);
    mask = size - 1;
    count = 0;
  }

  void place(uint64_t key, int value) {
    size_t slot = static_cast<size_t>(mixKey(key)) & mask;
    while (keys[slot] != 0) slot = (slot + 1) & mask;
    keys[slot] = key;
    values[slot] = value;
    ++count;
  }

  void grow() {
    std::vector<uint64_t> oldKeys = std::move(keys);
    std::vector<int> oldValues = std::move(values);
    keys.assign(oldKeys.size() * 2, 0);
    values.assign(oldKeys.size() * 2, -1);
    mask = keys.size() - 1;
    count = 0;
    for (size_t index = 0; index < oldKeys.size(); ++index) {
      if (oldKeys[index] != 0) place(oldKeys[index], oldValues[index]);
    }
  }

  int find(uint64_t key) const {
    size_t slot = static_cast<size_t>(mixKey(key)) & mask;
    while (keys[slot] != 0) {
      if (keys[slot] == key) return values[slot];
      slot = (slot + 1) & mask;
    }
    return -1;
  }

  void insert(uint64_t key, int value) {
    if ((count + 1) * 2 > keys.size()) grow();
    place(key, value);
  }
};

struct PendingEntry {
  int price;
  int id;
};

struct LaterEntry {
  const std::vector<std::string_view>* nameTexts;

  bool operator()(const PendingEntry& left, const PendingEntry& right) const {
    if (left.price != right.price) return left.price > right.price;
    return (*nameTexts)[left.id] > (*nameTexts)[right.id];
  }
};

}

int main() {
  std::vector<char> input;
  {
    char block[1 << 16];
    size_t got = 0;
    while ((got = std::fread(block, 1, sizeof(block), stdin)) > 0) {
      input.insert(input.end(), block, block + got);
    }
  }
  if (input.empty()) return 0;
  const char* position = input.data();
  const char* end = input.data() + input.size();
  int instructionCount = readInt(position, end);
  std::vector<int> prices;
  std::vector<uint64_t> packedNames;
  std::vector<std::string_view> nameTexts;
  prices.reserve(static_cast<size_t>(instructionCount) + 1);
  packedNames.reserve(static_cast<size_t>(instructionCount) + 1);
  nameTexts.reserve(static_cast<size_t>(instructionCount) + 1);
  NameTable table;
  table.init(1024);
  LaterEntry later;
  later.nameTexts = &nameTexts;
  std::priority_queue<PendingEntry, std::vector<PendingEntry>, LaterEntry> pending(later);
  std::vector<char> output;
  output.reserve(1 << 20);
  auto appendInt = [&output](int value) {
    char digits[12];
    int length = 0;
    if (value == 0) digits[length++] = '0';
    while (value > 0) {
      digits[length++] = static_cast<char>('0' + value % 10);
      value /= 10;
    }
    while (length > 0) output.push_back(digits[--length]);
  };
  for (int day = 1; day <= instructionCount; ++day) {
    position = skipSpace(position, end);
    char kind = *position++;
    if (kind == '3') {
      position = skipSpace(position, end);
      while (position < end && !isSpace(*position)) ++position;
      while (!pending.empty()) {
        PendingEntry top = pending.top();
        pending.pop();
        if (prices[top.id] == top.price) {
          std::string_view name = nameTexts[top.id];
          output.insert(output.end(), name.begin(), name.end());
          output.push_back(' ');
          appendInt(day);
          output.push_back('\n');
          prices[top.id] = -1;
          break;
        }
      }
    } else {
      position = skipSpace(position, end);
      const char* nameStart = position;
      uint64_t packed = 0;
      while (position < end && !isSpace(*position)) {
        packed = (packed << 6) | static_cast<uint64_t>(letterCode(*position));
        ++position;
      }
      const char* nameEnd = position;
      int value = readInt(position, end);
      int id = table.find(packed);
      if (id < 0) {
        id = static_cast<int>(prices.size());
        prices.push_back(value);
        packedNames.push_back(packed);
        nameTexts.push_back(
            std::string_view(nameStart, static_cast<size_t>(nameEnd - nameStart)));
        table.insert(packed, id);
      } else {
        prices[id] = value;
      }
      pending.push(PendingEntry{value, id});
    }
  }
  if (!output.empty()) std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}

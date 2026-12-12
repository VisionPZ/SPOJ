#include <cstdio>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class FastInput {
 public:
  bool readInt(int& value) {
    int current = nextChar();
    while (current != EOF && !isDigit(current) && current != '-') current = nextChar();
    if (current == EOF) return false;
    bool negative = current == '-';
    if (negative) current = nextChar();
    long long parsed = 0;
    while (current >= '0' && current <= '9') {
      parsed = parsed * 10 + (current - '0');
      current = nextChar();
    }
    value = static_cast<int>(negative ? -parsed : parsed);
    return true;
  }

  bool readToken(std::string& token) {
    int current = nextChar();
    while (current != EOF && isSpace(current)) current = nextChar();
    if (current == EOF) return false;
    token.clear();
    while (current != EOF && !isSpace(current)) {
      token.push_back(static_cast<char>(current));
      current = nextChar();
    }
    return true;
  }

 private:
  static bool isDigit(int character) { return character >= '0' && character <= '9'; }
  static bool isSpace(int character) {
    return character == ' ' || character == '\n' || character == '\r' || character == '\t';
  }
  int nextChar() {
    if (position_ == length_) {
      length_ = static_cast<int>(std::fread(buffer_, 1, sizeof(buffer_), stdin));
      position_ = 0;
      if (length_ == 0) return EOF;
    }
    return static_cast<unsigned char>(buffer_[position_++]);
  }
  char buffer_[1 << 16];
  int position_ = 0;
  int length_ = 0;
};

class DisjointSet {
 public:
  explicit DisjointSet(int capacity) : parent_(capacity), size_(capacity, 1) {
    for (int index = 0; index < capacity; index++) parent_[index] = index;
  }

  int find(int node) {
    while (parent_[node] != node) {
      parent_[node] = parent_[parent_[node]];
      node = parent_[node];
    }
    return node;
  }

  int unite(int first, int second) {
    first = find(first);
    second = find(second);
    if (first == second) return size_[first];
    if (size_[first] < size_[second]) std::swap(first, second);
    parent_[second] = first;
    size_[first] += size_[second];
    return size_[first];
  }

 private:
  std::vector<int> parent_;
  std::vector<int> size_;
};

int main() {
  FastInput input;
  int caseCount;
  if (!input.readInt(caseCount)) return 0;
  std::string output;
  output.reserve(1 << 20);
  std::string firstName;
  std::string secondName;
  while (caseCount-- > 0) {
    int relationCount;
    if (!input.readInt(relationCount)) return 0;
    std::unordered_map<std::string, int> ids;
    ids.reserve(static_cast<size_t>(relationCount) * 2 + 1);
    DisjointSet circles(2 * relationCount + 1);
    int nextId = 0;
    for (int relation = 0; relation < relationCount; relation++) {
      if (!input.readToken(firstName) || !input.readToken(secondName)) return 0;
      int firstId = ids.try_emplace(firstName, nextId).first->second;
      if (firstId == nextId) nextId++;
      int secondId = ids.try_emplace(secondName, nextId).first->second;
      if (secondId == nextId) nextId++;
      output += std::to_string(circles.unite(firstId, secondId));
      output.push_back('\n');
    }
  }
  if (std::fwrite(output.data(), 1, output.size(), stdout) != output.size()) return 1;
  return 0;
}

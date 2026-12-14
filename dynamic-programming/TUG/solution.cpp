#include <cstdio>
#include <vector>

namespace {

char buffer[1 << 16];
int position = 0;
int length = 0;

int readInt() {
  while (true) {
    if (position == length) {
      length = static_cast<int>(std::fread(buffer, 1, sizeof buffer, stdin));
      position = 0;
      if (length <= 0) return -1;
    }
    char c = buffer[position];
    if (c >= '0' && c <= '9') break;
    position++;
  }
  int value = 0;
  while (true) {
    if (position == length) {
      length = static_cast<int>(std::fread(buffer, 1, sizeof buffer, stdin));
      position = 0;
      if (length <= 0) return value;
    }
    char c = buffer[position];
    if (c < '0' || c > '9') {
      position++;
      return value;
    }
    value = value * 10 + (c - '0');
    position++;
  }
}

bool splittable(const std::vector<int>& values) {
  int total = 0;
  for (int value : values) total += value;
  std::vector<char> seen(static_cast<size_t>(total) + 1, 0);
  int count = static_cast<int>(values.size());
  int masks = 1 << count;
  for (int mask = 0; mask < masks; mask++) {
    int sum = 0;
    for (int index = 0; index < count; index++) {
      if ((mask >> index) & 1) sum += values[static_cast<size_t>(index)];
    }
    if (seen[static_cast<size_t>(sum)]) return true;
    seen[static_cast<size_t>(sum)] = 1;
  }
  return false;
}

}

int main() {
  int caseCount = readInt();
  if (caseCount <= 0) return 0;
  while (caseCount > 0) {
    caseCount--;
    int people = readInt();
    if (people <= 0) return 0;
    bool possible = people >= 10;
    if (possible) {
      for (int index = 0; index < people; index++) {
        if (readInt() < 0) return 0;
      }
    } else {
      std::vector<int> values(static_cast<size_t>(people));
      for (int index = 0; index < people; index++) {
        int value = readInt();
        if (value < 0) return 0;
        values[static_cast<size_t>(index)] = value;
      }
      possible = splittable(values);
    }
    std::printf("%s\n", possible ? "YES" : "NO");
  }
  return 0;
}

#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <vector>

namespace {

struct Input {
  std::vector<char> data;
  std::size_t position = 0;

  bool load() {
    char chunk[1 << 16];
    std::size_t got;
    while ((got = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) {
      data.insert(data.end(), chunk, chunk + got);
    }
    return std::ferror(stdin) == 0;
  }

  bool readInt(int& value) {
    const std::size_t size = data.size();
    while (position < size && (data[position] < '0' || data[position] > '9')) {
      position++;
    }
    if (position >= size) return false;
    int result = 0;
    while (position < size && data[position] >= '0' && data[position] <= '9') {
      result = result * 10 + (data[position] - '0');
      position++;
    }
    value = result;
    return true;
  }
};

struct Output {
  char buffer[1 << 20];
  std::size_t used = 0;

  ~Output() { flush(); }

  void flush() {
    if (used > 0) {
      std::fwrite(buffer, 1, used, stdout);
      used = 0;
    }
  }

  void reserve() {
    if (used + 16 > sizeof buffer) flush();
  }

  void putChar(char value) {
    buffer[used++] = value;
  }

  void putText(const char* text) {
    while (*text != '\0') {
      reserve();
      buffer[used++] = *text;
      text++;
    }
  }

  void putInt(int value) {
    reserve();
    if (value == 0) {
      buffer[used++] = '0';
      return;
    }
    char digits[12];
    int count = 0;
    while (value > 0) {
      digits[count++] = static_cast<char>('0' + value % 10);
      value /= 10;
    }
    while (count > 0) {
      buffer[used++] = digits[--count];
    }
  }
};

}

int main() {
  Input input;
  if (!input.load()) return 0;
  Output output;
  int caseCount;
  if (!input.readInt(caseCount)) return 0;
  std::vector<int> values;
  std::vector<int> queryLeft;
  std::vector<int> queryRight;
  std::vector<int> answer;
  std::vector<int> prefixChanges;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int elementCount;
    int queryCount;
    if (!input.readInt(elementCount) || !input.readInt(queryCount)) return 0;
    values.resize(elementCount);
    bool nonDecreasing = true;
    for (int index = 0; index < elementCount; index++) {
      if (!input.readInt(values[index])) return 0;
      if (index > 0 && values[index] < values[index - 1]) nonDecreasing = false;
    }
    queryLeft.resize(queryCount);
    queryRight.resize(queryCount);
    for (int query = 0; query < queryCount; query++) {
      if (!input.readInt(queryLeft[query]) || !input.readInt(queryRight[query])) {
        return 0;
      }
    }
    answer.resize(queryCount);
    if (nonDecreasing) {
      prefixChanges.resize(elementCount + 1);
      prefixChanges[0] = 0;
      prefixChanges[1] = 0;
      for (int index = 2; index <= elementCount; index++) {
        prefixChanges[index] = prefixChanges[index - 1] +
                               (values[index - 1] != values[index - 2] ? 1 : 0);
      }
      for (int query = 0; query < queryCount; query++) {
        answer[query] = 1 + prefixChanges[queryRight[query]] -
                        prefixChanges[queryLeft[query]];
      }
    } else {
      std::vector<int> ordered(values);
      std::sort(ordered.begin(), ordered.end());
      ordered.erase(std::unique(ordered.begin(), ordered.end()), ordered.end());
      int distinctValues = static_cast<int>(ordered.size());
      std::vector<int> compressed(elementCount);
      for (int index = 0; index < elementCount; index++) {
        compressed[index] = static_cast<int>(
            std::lower_bound(ordered.begin(), ordered.end(), values[index]) -
            ordered.begin()) + 1;
      }
      std::vector<int> head(elementCount + 1, -1);
      std::vector<int> next(queryCount);
      for (int query = 0; query < queryCount; query++) {
        next[query] = head[queryRight[query]];
        head[queryRight[query]] = query;
      }
      std::vector<int> tree(elementCount + 1, 0);
      std::vector<int> lastPosition(distinctValues + 1, 0);
      for (int end = 1; end <= elementCount; end++) {
        int value = compressed[end - 1];
        int previous = lastPosition[value];
        if (previous != 0) {
          for (int node = previous; node <= elementCount; node += node & -node) {
            tree[node] -= 1;
          }
        }
        for (int node = end; node <= elementCount; node += node & -node) {
          tree[node] += 1;
        }
        lastPosition[value] = end;
        for (int query = head[end]; query != -1; query = next[query]) {
          int total = 0;
          for (int node = end; node > 0; node -= node & -node) {
            total += tree[node];
          }
          for (int node = queryLeft[query] - 1; node > 0; node -= node & -node) {
            total -= tree[node];
          }
          answer[query] = total;
        }
      }
    }
    output.putText("Case ");
    output.putInt(caseIndex);
    output.putChar(':');
    output.putChar('\n');
    for (int query = 0; query < queryCount; query++) {
      output.putInt(answer[query]);
      output.putChar('\n');
    }
  }
  output.flush();
  return 0;
}

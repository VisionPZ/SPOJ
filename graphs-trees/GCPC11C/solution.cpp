#include <cstdio>
#include <string>
#include <vector>

namespace {
constexpr int kBufferSize = 1 << 16;
char inputBuffer[kBufferSize];
int inputPosition = 0;
int inputLength = 0;

bool refill() {
  inputLength = static_cast<int>(std::fread(inputBuffer, 1, kBufferSize, stdin));
  inputPosition = 0;
  return inputLength > 0;
}

bool readInt(int &value) {
  int ch = 0;
  do {
    if (inputPosition >= inputLength && !refill()) return false;
    ch = inputBuffer[inputPosition++];
  } while (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t');
  int result = 0;
  while (ch >= '0' && ch <= '9') {
    result = result * 10 + (ch - '0');
    if (inputPosition >= inputLength && !refill()) {
      value = result;
      return true;
    }
    ch = inputBuffer[inputPosition++];
  }
  value = result;
  return true;
}
}

int main() {
  int testCount = 0;
  if (!readInt(testCount)) return 0;
  std::string output;
  for (int test = 0; test < testCount; test++) {
    int switchCount = 0;
    int hintCount = 0;
    if (!readInt(switchCount) || !readInt(hintCount)) return 0;
    std::vector<std::vector<int>> dependents(switchCount + 1);
    std::vector<int> indegree(switchCount + 1, 0);
    for (int hint = 0; hint < hintCount; hint++) {
      int before = 0;
      int after = 0;
      if (!readInt(before) || !readInt(after)) return 0;
      dependents[before].push_back(after);
      indegree[after]++;
    }
    std::vector<int> available;
    available.reserve(switchCount);
    for (int node = 1; node <= switchCount; node++) {
      if (indegree[node] == 0) available.push_back(node);
    }
    std::vector<int> order;
    order.reserve(switchCount);
    bool multiple = false;
    while (!available.empty()) {
      if (available.size() > 1) multiple = true;
      const int node = available.back();
      available.pop_back();
      order.push_back(node);
      for (const int next : dependents[node]) {
        if (--indegree[next] == 0) available.push_back(next);
      }
    }
    if (static_cast<int>(order.size()) < switchCount) {
      output += "recheck hints\n";
    } else if (multiple) {
      output += "missing hints\n";
    } else {
      for (int index = 0; index < switchCount; index++) {
        if (index > 0) output += ' ';
        output += std::to_string(order[index]);
      }
      output += '\n';
    }
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}

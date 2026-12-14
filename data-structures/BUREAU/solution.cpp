#include <cstdio>
#include <string>
#include <vector>

static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static int nextInt(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) pos++;
  int value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + (data[pos] - '0');
    pos++;
  }
  return value;
}

static void appendInt(std::string &out, int value) {
  char digits[12];
  int length = 0;
  do {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  while (length > 0) out.push_back(digits[--length]);
}

int main() {
  std::string data = readInputBytes();
  size_t pos = 0;
  int caseCount = nextInt(data, pos);
  std::vector<int> cancelled;
  std::vector<char> active;
  std::string output;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int lawCount = nextInt(data, pos);
    cancelled.assign(lawCount + 1, 0);
    for (int law = 1; law <= lawCount; law++) {
      while (pos < data.size() && data[pos] <= ' ') pos++;
      bool isCancel = pos < data.size() && data[pos] == 'c';
      while (pos < data.size() && data[pos] > ' ') pos++;
      if (isCancel) cancelled[law] = nextInt(data, pos);
    }
    active.assign(lawCount + 1, 1);
    for (int law = lawCount; law >= 1; law--) {
      if (active[law] && cancelled[law] != 0) active[cancelled[law]] = 0;
    }
    int count = 0;
    for (int law = 1; law <= lawCount; law++) {
      if (active[law]) count++;
    }
    appendInt(output, count);
    output.push_back('\n');
    bool first = true;
    for (int law = 1; law <= lawCount; law++) {
      if (!active[law]) continue;
      if (!first) output.push_back(' ');
      appendInt(output, law);
      first = false;
    }
    output.push_back('\n');
  }
  if (!output.empty()) std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}

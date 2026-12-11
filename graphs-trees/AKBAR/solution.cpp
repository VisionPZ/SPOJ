#include <cstdio>
#include <utility>
#include <vector>

static const int bufferSize = 1 << 16;
static char inputBuffer[bufferSize];
static int inputLength;
static int inputPosition;

static bool readInt(int &value) {
  while (true) {
    if (inputPosition == inputLength) {
      inputLength = static_cast<int>(std::fread(inputBuffer, 1, bufferSize, stdin));
      inputPosition = 0;
      if (inputLength == 0) return false;
    }
    if (inputBuffer[inputPosition] > ' ') break;
    inputPosition++;
  }
  value = 0;
  while (true) {
    if (inputPosition == inputLength) {
      inputLength = static_cast<int>(std::fread(inputBuffer, 1, bufferSize, stdin));
      inputPosition = 0;
      if (inputLength == 0) return true;
    }
    const char current = inputBuffer[inputPosition];
    if (current <= ' ') {
      inputPosition++;
      return true;
    }
    value = value * 10 + (current - '0');
    inputPosition++;
  }
}

int main() {
  int caseCount;
  if (!readInt(caseCount)) return 0;
  while (caseCount--) {
    int cityCount, roadCount, soldierCount;
    readInt(cityCount);
    readInt(roadCount);
    readInt(soldierCount);
    std::vector<std::vector<int>> adjacency(cityCount + 1);
    for (int index = 0; index < roadCount; index++) {
      int first, second;
      readInt(first);
      readInt(second);
      adjacency[first].push_back(second);
      adjacency[second].push_back(first);
    }
    std::vector<int> claimed(cityCount + 1, -1);
    std::vector<std::pair<int, int>> pending;
    pending.reserve(cityCount);
    bool conflict = false;
    for (int soldier = 0; soldier < soldierCount; soldier++) {
      int city, strength;
      readInt(city);
      readInt(strength);
      if (claimed[city] != -1) {
        conflict = true;
        continue;
      }
      claimed[city] = soldier;
      pending.push_back({city, strength});
    }
    int covered = 0;
    for (int city = 1; city <= cityCount; city++) {
      if (claimed[city] != -1) covered++;
    }
    for (std::size_t head = 0; head < pending.size(); head++) {
      const int node = pending[head].first;
      const int remaining = pending[head].second;
      if (remaining == 0) continue;
      for (const int next : adjacency[node]) {
        if (claimed[next] == -1) {
          claimed[next] = claimed[node];
          covered++;
          pending.push_back({next, remaining - 1});
        } else if (claimed[next] != claimed[node]) {
          conflict = true;
        }
      }
    }
    std::printf("%s\n", (!conflict && covered == cityCount) ? "Yes" : "No");
  }
  return 0;
}

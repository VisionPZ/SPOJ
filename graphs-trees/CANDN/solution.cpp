#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

namespace {

const long long INF = (1LL << 62);
const int BUFFER_SIZE = 1 << 20;

char buffer[BUFFER_SIZE];
int bufferPosition = 0;
int bufferLength = 0;

int readCharacter() {
  if (bufferPosition == bufferLength) {
    bufferLength = static_cast<int>(std::fread(buffer, 1, BUFFER_SIZE, stdin));
    bufferPosition = 0;
    if (bufferLength == 0) return -1;
  }
  return static_cast<unsigned char>(buffer[bufferPosition++]);
}

bool readInteger(int& value) {
  int character = readCharacter();
  while (character == ' ' || character == '\n' || character == '\r' ||
         character == '\t') {
    character = readCharacter();
  }
  if (character < 0) return false;
  int sign = 1;
  if (character == '-') {
    sign = -1;
    character = readCharacter();
  }
  int result = 0;
  while (character >= '0' && character <= '9') {
    result = result * 10 + (character - '0');
    character = readCharacter();
  }
  value = sign * result;
  return true;
}

std::vector<long long> shortestPaths(
    int junctionCount,
    const std::vector<std::vector<std::pair<int, int>>>& adjacency,
    int source) {
  std::vector<long long> distance(junctionCount + 1, INF);
  std::priority_queue<std::pair<long long, int>,
                      std::vector<std::pair<long long, int>>,
                      std::greater<std::pair<long long, int>>>
      pending;
  distance[source] = 0;
  pending.push({0, source});
  while (!pending.empty()) {
    std::pair<long long, int> current = pending.top();
    pending.pop();
    long long currentDistance = current.first;
    int junction = current.second;
    if (currentDistance != distance[junction]) continue;
    for (const std::pair<int, int>& street : adjacency[junction]) {
      int next = street.first;
      long long candidate = currentDistance + street.second;
      if (candidate < distance[next]) {
        distance[next] = candidate;
        pending.push({candidate, next});
      }
    }
  }
  return distance;
}

}

int main() {
  int junctionCount;
  while (readInteger(junctionCount)) {
    int bar;
    int charlyHome;
    int nitoHome;
    int streetCount;
    if (!readInteger(bar) || !readInteger(charlyHome) ||
        !readInteger(nitoHome) || !readInteger(streetCount)) {
      break;
    }
    if (junctionCount == -1) break;
    std::vector<std::vector<std::pair<int, int>>> adjacency(
        junctionCount + 1);
    bool failed = false;
    for (int street = 0; street < streetCount; street++) {
      int first;
      int second;
      int length;
      if (!readInteger(first) || !readInteger(second) ||
          !readInteger(length)) {
        failed = true;
        break;
      }
      adjacency[first].push_back({second, length});
      adjacency[second].push_back({first, length});
    }
    if (failed) break;
    std::vector<long long> fromBar = shortestPaths(junctionCount, adjacency, bar);
    std::vector<long long> fromCharly =
        shortestPaths(junctionCount, adjacency, charlyHome);
    std::vector<long long> fromNito =
        shortestPaths(junctionCount, adjacency, nitoHome);
    long long charlyDistance = fromBar[charlyHome];
    long long nitoDistance = fromBar[nitoHome];
    long long together = 0;
    for (int junction = 1; junction <= junctionCount; junction++) {
      if (fromBar[junction] >= INF / 2) continue;
      if (fromBar[junction] + fromCharly[junction] != charlyDistance) continue;
      if (fromBar[junction] + fromNito[junction] != nitoDistance) continue;
      if (fromBar[junction] > together) together = fromBar[junction];
    }
    std::printf("%lld %lld %lld\n", together, charlyDistance - together,
                nitoDistance - together);
  }
  return 0;
}

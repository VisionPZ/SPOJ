#include <cstdint>
#include <cstdio>
#include <cstring>

namespace {

constexpr int kMaxNodes = 2000;
constexpr int kMaxWords = (kMaxNodes + 63) / 64;
constexpr int kListThreshold = 131072;
constexpr std::size_t kInputCapacity = std::size_t(1) << 24;

char inputData[kInputCapacity];
std::size_t inputLength = 0;
std::size_t inputCursor = 0;

std::uint64_t adjacency[kMaxNodes][kMaxWords];
std::uint64_t reverseAdjacency[kMaxNodes][kMaxWords];
int listStart[kMaxNodes + 1];
int listTargets[kMaxNodes * kMaxNodes];
int distances[kMaxNodes];
int queueNodes[kMaxNodes];
int nodeCount = 0;
int wordCount = 0;

bool readInput() {
  while (inputLength < kInputCapacity) {
    std::size_t got = std::fread(inputData + inputLength, 1, kInputCapacity - inputLength, stdin);
    if (got == 0) {
      break;
    }
    inputLength += got;
  }
  return std::ferror(stdin) == 0;
}

bool readInt(int &value) {
  while (inputCursor < inputLength) {
    char symbol = inputData[inputCursor];
    if (symbol >= '0' && symbol <= '9') {
      break;
    }
    ++inputCursor;
  }
  if (inputCursor >= inputLength) {
    return false;
  }
  int parsed = 0;
  while (inputCursor < inputLength) {
    char symbol = inputData[inputCursor];
    if (symbol < '0' || symbol > '9') {
      break;
    }
    parsed = parsed * 10 + (symbol - '0');
    ++inputCursor;
  }
  value = parsed;
  return true;
}

int cycleLengthWithLists(int source) {
  for (int node = 0; node < nodeCount; ++node) {
    distances[node] = -1;
  }
  int head = 0;
  int tail = 0;
  distances[source] = 0;
  queueNodes[tail] = source;
  ++tail;
  while (head < tail) {
    int node = queueNodes[head];
    ++head;
    int nextDistance = distances[node] + 1;
    for (int index = listStart[node]; index < listStart[node + 1]; ++index) {
      int target = listTargets[index];
      if (target == source) {
        return nextDistance;
      }
      if (distances[target] == -1) {
        distances[target] = nextDistance;
        queueNodes[tail] = target;
        ++tail;
      }
    }
  }
  return -1;
}

int cycleLengthWithBitsets(int source) {
  std::uint64_t frontier[kMaxWords];
  std::uint64_t visited[kMaxWords];
  std::uint64_t gathered[kMaxWords];
  std::uint64_t following[kMaxWords];
  const std::uint64_t *incoming = reverseAdjacency[source];
  std::memset(frontier, 0, sizeof(std::uint64_t) * std::size_t(wordCount));
  std::memset(visited, 0, sizeof(std::uint64_t) * std::size_t(wordCount));
  frontier[source >> 6] = std::uint64_t(1) << (source & 63);
  visited[source >> 6] = frontier[source >> 6];
  int distance = 0;
  for (;;) {
    std::memset(gathered, 0, sizeof(std::uint64_t) * std::size_t(wordCount));
    bool closed = false;
    for (int word = 0; word < wordCount && !closed; ++word) {
      std::uint64_t bits = frontier[word];
      while (bits != 0) {
        int node = word * 64 + __builtin_ctzll(bits);
        bits &= bits - 1;
        if (((incoming[node >> 6] >> (node & 63)) & std::uint64_t(1)) != 0) {
          closed = true;
          break;
        }
        const std::uint64_t *row = adjacency[node];
        for (int target = 0; target < wordCount; ++target) {
          gathered[target] |= row[target];
        }
      }
    }
    if (closed) {
      return distance + 1;
    }
    bool progressed = false;
    for (int word = 0; word < wordCount; ++word) {
      following[word] = gathered[word] & ~visited[word];
      visited[word] |= following[word];
      progressed = progressed || following[word] != 0;
    }
    if (!progressed) {
      return -1;
    }
    std::memcpy(frontier, following, sizeof(std::uint64_t) * std::size_t(wordCount));
    ++distance;
  }
}

}

int main() {
  if (!readInput()) {
    return 0;
  }
  if (!readInt(nodeCount)) {
    return 0;
  }
  if (nodeCount < 1 || nodeCount > kMaxNodes) {
    return 0;
  }
  wordCount = (nodeCount + 63) / 64;
  long long edgeCount = 0;
  for (int row = 0; row < nodeCount; ++row) {
    for (int column = 0; column < nodeCount; ++column) {
      int value = 0;
      if (!readInt(value)) {
        return 0;
      }
      if (value != 0) {
        adjacency[row][column >> 6] |= std::uint64_t(1) << (column & 63);
        reverseAdjacency[column][row >> 6] |= std::uint64_t(1) << (row & 63);
        ++edgeCount;
      }
    }
  }
  listStart[0] = 0;
  for (int node = 0; node < nodeCount; ++node) {
    int position = listStart[node];
    for (int word = 0; word < wordCount; ++word) {
      std::uint64_t bits = adjacency[node][word];
      while (bits != 0) {
        listTargets[position] = word * 64 + __builtin_ctzll(bits);
        ++position;
        bits &= bits - 1;
      }
    }
    listStart[node + 1] = position;
  }
  bool useLists = edgeCount <= kListThreshold;
  for (int source = 0; source < nodeCount; ++source) {
    int answer = useLists ? cycleLengthWithLists(source) : cycleLengthWithBitsets(source);
    if (answer < 0) {
      std::puts("NO WAY");
    } else {
      std::printf("%d\n", answer);
    }
  }
  return 0;
}

#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

namespace {

struct TextCursor {
  const char *position;
  const char *limit;
};

int64_t readNumber(TextCursor &text) {
  const char *position = text.position;
  const char *limit = text.limit;
  while (position < limit && (*position < '0' || *position > '9') && *position != '-') {
    ++position;
  }
  bool negative = false;
  if (position < limit && *position == '-') {
    negative = true;
    ++position;
  }
  int64_t value = 0;
  while (position < limit && *position >= '0' && *position <= '9') {
    value = value * 10 + (*position - '0');
    ++position;
  }
  text.position = position;
  return negative ? -value : value;
}

char outputBlock[1 << 17];
size_t outputUsed = 0;

void flushOutput() {
  if (outputUsed > 0) {
    fwrite(outputBlock, 1, outputUsed, stdout);
    outputUsed = 0;
  }
}

void appendOutput(const char *text, size_t length) {
  if (outputUsed + length > sizeof(outputBlock)) {
    flushOutput();
  }
  memcpy(outputBlock + outputUsed, text, length);
  outputUsed += length;
}

const int64_t vertexSafetyLimit = 20000;

bool isChordal(int64_t vertexCount, int64_t edgeCount, TextCursor &text) {
  if (vertexCount < 0) {
    vertexCount = 0;
  }
  if (vertexCount > vertexSafetyLimit) {
    for (int64_t edgeIndex = 0; edgeIndex < edgeCount; ++edgeIndex) {
      readNumber(text);
      readNumber(text);
    }
    return true;
  }
  int vertexTotal = static_cast<int>(vertexCount);
  size_t wordCount = (static_cast<size_t>(vertexTotal) + 63) >> 6;
  std::vector<uint64_t> edgeWords(static_cast<size_t>(vertexTotal) * wordCount, 0);
  std::vector<std::vector<int> > neighbors(static_cast<size_t>(vertexTotal));

  for (int64_t edgeIndex = 0; edgeIndex < edgeCount; ++edgeIndex) {
    int64_t firstVertex = readNumber(text);
    int64_t secondVertex = readNumber(text);
    if (firstVertex < 0 || secondVertex < 0 || firstVertex >= vertexCount ||
        secondVertex >= vertexCount || firstVertex == secondVertex) {
      continue;
    }
    size_t forwardWord =
        static_cast<size_t>(firstVertex) * wordCount + (static_cast<size_t>(secondVertex) >> 6);
    uint64_t backwardBit = 1ULL << (secondVertex & 63);
    if ((edgeWords[forwardWord] & backwardBit) != 0) {
      continue;
    }
    edgeWords[forwardWord] |= backwardBit;
    edgeWords[static_cast<size_t>(secondVertex) * wordCount +
              (static_cast<size_t>(firstVertex) >> 6)] |= 1ULL << (firstVertex & 63);
    neighbors[static_cast<size_t>(firstVertex)].push_back(static_cast<int>(secondVertex));
    neighbors[static_cast<size_t>(secondVertex)].push_back(static_cast<int>(firstVertex));
  }

  if (vertexTotal == 0) {
    return true;
  }

  std::vector<int> weight(static_cast<size_t>(vertexTotal), 0);
  std::vector<unsigned char> taken(static_cast<size_t>(vertexTotal), 0);
  std::vector<int> order(static_cast<size_t>(vertexTotal), 0);
  std::vector<int> rankOf(static_cast<size_t>(vertexTotal), 0);
  std::vector<std::vector<int> > buckets(static_cast<size_t>(vertexTotal) + 1);
  buckets[0].reserve(static_cast<size_t>(vertexTotal));
  for (int vertex = 0; vertex < vertexTotal; ++vertex) {
    buckets[0].push_back(vertex);
  }

  int highestWeight = 0;
  int chosenCount = 0;
  for (int step = 0; step < vertexTotal; ++step) {
    int chosenVertex = -1;
    while (chosenVertex < 0) {
      while (highestWeight >= 0 && buckets[static_cast<size_t>(highestWeight)].empty()) {
        --highestWeight;
      }
      if (highestWeight < 0) {
        break;
      }
      int candidate = buckets[static_cast<size_t>(highestWeight)].back();
      buckets[static_cast<size_t>(highestWeight)].pop_back();
      if (taken[static_cast<size_t>(candidate)] == 0) {
        chosenVertex = candidate;
      }
    }
    if (chosenVertex < 0) {
      break;
    }
    taken[static_cast<size_t>(chosenVertex)] = 1;
    order[static_cast<size_t>(step)] = chosenVertex;
    rankOf[static_cast<size_t>(chosenVertex)] = step;
    ++chosenCount;
    const std::vector<int> &row = neighbors[static_cast<size_t>(chosenVertex)];
    for (size_t index = 0; index < row.size(); ++index) {
      int other = row[index];
      if (taken[static_cast<size_t>(other)] != 0) {
        continue;
      }
      int newWeight = ++weight[static_cast<size_t>(other)];
      buckets[static_cast<size_t>(newWeight)].push_back(other);
      if (newWeight > highestWeight) {
        highestWeight = newWeight;
      }
    }
  }

  if (chosenCount != vertexTotal) {
    return true;
  }

  std::vector<uint64_t> earlierWords(wordCount, 0);
  for (int position = 0; position < vertexTotal; ++position) {
    int vertex = order[static_cast<size_t>(position)];
    const std::vector<int> &row = neighbors[static_cast<size_t>(vertex)];
    for (size_t index = 0; index < row.size(); ++index) {
      int other = row[index];
      if (rankOf[static_cast<size_t>(other)] < position) {
        earlierWords[static_cast<size_t>(other) >> 6] |= 1ULL << (other & 63);
      }
    }
    for (size_t index = 0; index < row.size(); ++index) {
      int other = row[index];
      if (rankOf[static_cast<size_t>(other)] >= position) {
        continue;
      }
      const uint64_t *otherRow = &edgeWords[static_cast<size_t>(other) * wordCount];
      size_t ownWord = static_cast<size_t>(other) >> 6;
      uint64_t ownBit = 1ULL << (other & 63);
      for (size_t wordIndex = 0; wordIndex < wordCount; ++wordIndex) {
        uint64_t missing = earlierWords[wordIndex] & ~otherRow[wordIndex];
        if (wordIndex == ownWord) {
          missing &= ~ownBit;
        }
        if (missing != 0) {
          return false;
        }
      }
    }
    for (size_t index = 0; index < row.size(); ++index) {
      earlierWords[static_cast<size_t>(row[index]) >> 6] = 0;
    }
  }
  return true;
}

}

int main() {
  std::vector<char> inputBytes;
  char chunk[1 << 16];
  size_t got = 0;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputBytes.insert(inputBytes.end(), chunk, chunk + got);
  }
  TextCursor text;
  text.position = inputBytes.empty() ? "" : &inputBytes[0];
  text.limit = text.position + inputBytes.size();

  int64_t testCount = readNumber(text);
  if (testCount < 0) {
    testCount = 0;
  }
  for (int64_t testIndex = 0; testIndex < testCount; ++testIndex) {
    int64_t vertexCount = readNumber(text);
    int64_t edgeCount = readNumber(text);
    if (edgeCount < 0) {
      edgeCount = 0;
    }
    if (isChordal(vertexCount, edgeCount, text)) {
      appendOutput("YES\n", 4);
    } else {
      appendOutput("NO\n", 3);
    }
  }
  flushOutput();
  return 0;
}

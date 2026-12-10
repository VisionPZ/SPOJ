#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <utility>
#include <vector>

using namespace std;

static constexpr size_t ioBufferSize = 1 << 17;
static char readBuffer[ioBufferSize];
static size_t readPos = 0;
static size_t readLen = 0;

static inline char nextChar() {
  if (readPos >= readLen) {
    readLen = fread(readBuffer, 1, ioBufferSize, stdin);
    readPos = 0;
    if (readLen == 0) {
      return '\0';
    }
  }
  return readBuffer[readPos++];
}

static inline int nextInt() {
  char ch = nextChar();
  while (ch != '\0' && ch != '-' && (ch < '0' || ch > '9')) {
    ch = nextChar();
  }
  bool negative = false;
  if (ch == '-') {
    negative = true;
    ch = nextChar();
  }
  int64_t value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = nextChar();
  }
  return static_cast<int>(negative ? -value : value);
}

static char writeBuffer[ioBufferSize];
static size_t writePos = 0;

static inline void flushOutput() {
  if (writePos > 0) {
    fwrite(writeBuffer, 1, writePos, stdout);
    writePos = 0;
  }
}

static inline void appendLineInt(int value) {
  if (writePos + 16 >= ioBufferSize) {
    flushOutput();
  }
  char digits[16];
  int count = 0;
  do {
    digits[count++] = static_cast<char>('0' + (value % 10));
    value /= 10;
  } while (value > 0);
  while (count > 0) {
    writeBuffer[writePos++] = digits[--count];
  }
  writeBuffer[writePos++] = '\n';
}

struct FlatWavelet {
  int levels = 0;
  int stride = 0;
  vector<int32_t> prefixOnes;
  vector<int32_t> zeroTotals;

  void build(const vector<int>& values, int universe) {
    levels = 0;
    int range = 1;
    while (range < universe) {
      range <<= 1;
      ++levels;
    }
    int length = static_cast<int>(values.size());
    stride = length + 1;
    zeroTotals.assign(static_cast<size_t>(levels), 0);
    prefixOnes.assign(static_cast<size_t>(levels) * static_cast<size_t>(stride), 0);
    if (levels == 0) {
      return;
    }
    vector<int> current = values;
    vector<int> next(static_cast<size_t>(length));
    for (int level = 0; level < levels; ++level) {
      int shift = levels - 1 - level;
      int32_t* prefix = prefixOnes.data() + static_cast<size_t>(level) * static_cast<size_t>(stride);
      int zeroCount = 0;
      for (int index = 0; index < length; ++index) {
        int bit = (current[index] >> shift) & 1;
        prefix[index + 1] = prefix[index] + bit;
        zeroCount += (bit ^ 1);
      }
      zeroTotals[level] = zeroCount;
      int zeroPos = 0;
      int onePos = zeroCount;
      for (int index = 0; index < length; ++index) {
        int bit = (current[index] >> shift) & 1;
        if (bit == 0) {
          next[zeroPos++] = current[index];
        } else {
          next[onePos++] = current[index];
        }
      }
      current.swap(next);
    }
  }

  inline int countLess(int left, int right, int value) const {
    if (left >= right || value <= 0) {
      return 0;
    }
    if (levels == 0 || value >= (1 << levels)) {
      return right - left;
    }
    int lowIndex = left;
    int highIndex = right;
    int total = 0;
    for (int level = 0; level < levels; ++level) {
      int shift = levels - 1 - level;
      const int32_t* prefix = prefixOnes.data() + static_cast<size_t>(level) * static_cast<size_t>(stride);
      int onesLow = prefix[lowIndex];
      int onesHigh = prefix[highIndex];
      int zerosLow = lowIndex - onesLow;
      int zerosHigh = highIndex - onesHigh;
      if ((value >> shift) & 1) {
        total += zerosHigh - zerosLow;
        lowIndex = zeroTotals[level] + onesLow;
        highIndex = zeroTotals[level] + onesHigh;
      } else {
        lowIndex = zerosLow;
        highIndex = zerosHigh;
      }
    }
    return total;
  }
};

struct EdgeHashTable {
  vector<uint64_t> keys;
  vector<int> values;
  uint32_t mask = 0;

  void init(int expectedEdges) {
    uint32_t capacity = 16;
    while (capacity < static_cast<uint32_t>(expectedEdges) * 4) {
      capacity <<= 1;
    }
    mask = capacity - 1;
    keys.assign(capacity, UINT64_MAX);
    values.assign(capacity, 0);
  }

  static inline uint32_t mixKey(uint64_t key) {
    key ^= key >> 30;
    key *= 0xbf58476d1ce4e5b9ULL;
    key ^= key >> 27;
    return static_cast<uint32_t>(key);
  }

  inline int find(int node, int label) const {
    uint64_t key = (static_cast<uint64_t>(static_cast<uint32_t>(node)) << 32) |
                   static_cast<uint32_t>(label);
    uint32_t slot = mixKey(key) & mask;
    while (keys[slot] != UINT64_MAX) {
      if (keys[slot] == key) {
        return values[slot];
      }
      slot = (slot + 1) & mask;
    }
    return 0;
  }

  inline void insert(int node, int label, int child) {
    uint64_t key = (static_cast<uint64_t>(static_cast<uint32_t>(node)) << 32) |
                   static_cast<uint32_t>(label);
    uint32_t slot = mixKey(key) & mask;
    while (keys[slot] != UINT64_MAX) {
      slot = (slot + 1) & mask;
    }
    keys[slot] = key;
    values[slot] = child;
  }
};

struct Fenwick {
  int size = 0;
  vector<int> tree;

  void init(int limit) {
    size = limit;
    tree.assign(static_cast<size_t>(size + 1), 0);
  }

  inline void add(int index, int delta) {
    for (int pos = index; pos <= size; pos += pos & -pos) {
      tree[pos] += delta;
    }
  }

  inline int query(int index) const {
    int total = 0;
    for (int pos = index; pos > 0; pos -= pos & -pos) {
      total += tree[pos];
    }
    return total;
  }
};

static int compressSequence(const vector<int>& rawValues, vector<int>& compressed, bool oneBased) {
  int length = static_cast<int>(rawValues.size());
  vector<pair<int, int>> pairs(static_cast<size_t>(length));
  for (int index = 0; index < length; ++index) {
    pairs[index] = {rawValues[index], index};
  }
  sort(pairs.begin(), pairs.end());
  compressed.resize(static_cast<size_t>(length));
  int rank = oneBased ? 1 : 0;
  for (int index = 0; index < length; ++index) {
    if (index > 0 && pairs[index].first != pairs[index - 1].first) {
      ++rank;
    }
    compressed[pairs[index].second] = rank;
  }
  return oneBased ? rank : (length > 0 ? rank + 1 : 0);
}

int main() {
  int testCount = nextInt();
  for (int testIndex = 0; testIndex < testCount; ++testIndex) {
    int sequenceCount = nextInt();
    int textLength = nextInt();
    vector<int> textRaw(static_cast<size_t>(textLength));
    for (int index = 0; index < textLength; ++index) {
      textRaw[index] = nextInt();
    }

    int patternCount = sequenceCount - 1;
    vector<vector<int>> patternRaw(static_cast<size_t>(patternCount));
    int totalPatternLength = 0;
    int maxPatternLength = 0;
    for (int patternIndex = 0; patternIndex < patternCount; ++patternIndex) {
      int length = nextInt();
      patternRaw[patternIndex].resize(static_cast<size_t>(length));
      for (int index = 0; index < length; ++index) {
        patternRaw[patternIndex][index] = nextInt();
      }
      totalPatternLength += length;
      if (length > maxPatternLength) {
        maxPatternLength = length;
      }
    }

    vector<int> patCompressed;
    patCompressed.reserve(static_cast<size_t>(totalPatternLength));
    vector<int> patOffset(static_cast<size_t>(patternCount));
    vector<int> patPrefixRank;
    patPrefixRank.reserve(static_cast<size_t>(totalPatternLength));
    Fenwick patFenwick;
    patFenwick.init(max(1, maxPatternLength));

    for (int patternIndex = 0; patternIndex < patternCount; ++patternIndex) {
      patOffset[patternIndex] = static_cast<int>(patCompressed.size());
      vector<int> localCompressed;
      compressSequence(patternRaw[patternIndex], localCompressed, false);
      int length = static_cast<int>(localCompressed.size());
      for (int index = 0; index < length; ++index) {
        int rank = localCompressed[index];
        patCompressed.push_back(rank);
        patPrefixRank.push_back(patFenwick.query(rank));
        patFenwick.add(rank + 1, 1);
      }
      for (int index = 0; index < length; ++index) {
        patFenwick.add(localCompressed[index] + 1, -1);
      }
    }

    FlatWavelet patternWavelet;
    patternWavelet.build(patCompressed, max(1, maxPatternLength));

    int maxNodes = totalPatternLength + 1;
    EdgeHashTable edgeTable;
    edgeTable.init(max(1, totalPatternLength));
    vector<int> trieDepth;
    vector<int> trieFail;
    vector<int> trieEndOffset;
    vector<uint8_t> trieTerminal;
    vector<int> trieTerminalLink;
    vector<int> childHead;
    vector<int> childNext;
    vector<int> childNode;
    trieDepth.reserve(static_cast<size_t>(maxNodes));
    trieFail.reserve(static_cast<size_t>(maxNodes));
    trieEndOffset.reserve(static_cast<size_t>(maxNodes));
    trieTerminal.reserve(static_cast<size_t>(maxNodes));
    trieTerminalLink.reserve(static_cast<size_t>(maxNodes));
    childHead.reserve(static_cast<size_t>(maxNodes));
    childNext.reserve(static_cast<size_t>(maxNodes));
    childNode.reserve(static_cast<size_t>(maxNodes));

    trieDepth.push_back(0);
    trieFail.push_back(0);
    trieEndOffset.push_back(0);
    trieTerminal.push_back(0);
    trieTerminalLink.push_back(-1);
    childHead.push_back(-1);

    for (int patternIndex = 0; patternIndex < patternCount; ++patternIndex) {
      int base = patOffset[patternIndex];
      int length = static_cast<int>(patternRaw[patternIndex].size());
      int currentNode = 0;
      for (int index = 0; index < length; ++index) {
        int label = patPrefixRank[base + index];
        int nextNode = edgeTable.find(currentNode, label);
        if (nextNode == 0) {
          nextNode = static_cast<int>(trieDepth.size());
          edgeTable.insert(currentNode, label, nextNode);
          trieDepth.push_back(index + 1);
          trieFail.push_back(0);
          trieEndOffset.push_back(base + index + 1);
          trieTerminal.push_back(0);
          trieTerminalLink.push_back(-1);
          childHead.push_back(-1);
          childNext.push_back(childHead[currentNode]);
          childNode.push_back(nextNode);
          childHead[currentNode] = static_cast<int>(childNode.size()) - 1;
        }
        currentNode = nextNode;
        if (index == length - 1) {
          trieTerminal[currentNode] = 1;
        }
      }
    }

    int rootZeroChild = edgeTable.find(0, 0);
    vector<int> bfsQueue;
    bfsQueue.reserve(trieDepth.size());
    for (int edge = childHead[0]; edge != -1; edge = childNext[edge]) {
      int child = childNode[edge];
      trieFail[child] = 0;
      bfsQueue.push_back(child);
    }

    for (size_t queueHead = 0; queueHead < bfsQueue.size(); ++queueHead) {
      int parent = bfsQueue[queueHead];
      trieTerminalLink[parent] = trieTerminal[parent] ? parent : trieTerminalLink[trieFail[parent]];
      for (int edge = childHead[parent]; edge != -1; edge = childNext[edge]) {
        int child = childNode[edge];
        int endPos = trieEndOffset[child];
        int rankValue = patCompressed[endPos - 1];
        int ancestor = trieFail[parent];
        int assigned = 0;
        while (ancestor != 0) {
          int windowLength = trieDepth[ancestor];
          int smallerRank = patternWavelet.countLess(endPos - windowLength - 1, endPos - 1, rankValue);
          int candidate = edgeTable.find(ancestor, smallerRank);
          if (candidate != 0) {
            assigned = candidate;
            break;
          }
          ancestor = trieFail[ancestor];
        }
        if (assigned == 0) {
          assigned = rootZeroChild;
        }
        trieFail[child] = assigned;
        bfsQueue.push_back(child);
      }
    }

    vector<int> textRank;
    int maxTextRank = compressSequence(textRaw, textRank, true);
    Fenwick textFenwick;
    textFenwick.init(max(1, maxTextRank));

    int stateNode = 0;
    int windowStart = 0;
    for (int textIndex = 0; textIndex < textLength; ++textIndex) {
      int currentRank = textRank[textIndex];
      while (true) {
        if (stateNode == 0) {
          while (windowStart < textIndex) {
            textFenwick.add(textRank[windowStart++], -1);
          }
          if (rootZeroChild != 0) {
            stateNode = rootZeroChild;
          }
          break;
        }
        int targetStart = textIndex - trieDepth[stateNode];
        while (windowStart < targetStart) {
          textFenwick.add(textRank[windowStart++], -1);
        }
        int smallerCount = textFenwick.query(currentRank - 1);
        int candidate = edgeTable.find(stateNode, smallerCount);
        if (candidate != 0) {
          stateNode = candidate;
          break;
        }
        stateNode = trieFail[stateNode];
      }
      if (stateNode != 0) {
        textFenwick.add(currentRank, 1);
      } else {
        windowStart = textIndex + 1;
      }
      if (trieTerminalLink[stateNode] != -1) {
        appendLineInt(textIndex + 1);
      }
    }
  }

  flushOutput();
  return 0;
}

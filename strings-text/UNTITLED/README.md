# UNTITLED — Untitled Problem (SPOJ)

<https://www.spoj.com/problems/UNTITLED/>

## Problem

Two sequences match when they have the same length and the same pairwise order. For each prefix of a text sequence, report the prefix length when some suffix matches one of the given patterns.

Input starts with the test count. Each test gives the number of sequences, then each sequence as a length followed by its integers. The first sequence is the text and the rest are patterns. Print matching prefix lengths in increasing order.

| item | bound |
|---|---|
| test cases | up to 3 |
| text length | up to 400000 |
| total pattern length | up to 100000 |
| integer value | up to 2^31 − 1 |
| repeated value inside a sequence | none |
| judge limit | 1000 ms, 1536 MB |

The total pattern length rules out comparing every suffix with every pattern.

Sample input:

```
2
2
1
1
1
2
3
3
3 1 2
2
4 5
2
10 1
```

Sample output:

```
1
2
3
```

## Idea

Rank each new value by how many earlier values in its sequence are smaller, like placing a card into a sorted hand. Two sequences match exactly when their rank lists match, so the original values stop mattering.

An Aho-Corasick trie stores pattern prefixes by these rank labels in an open-addressed hash table for O(1) transitions. All patterns are individually compressed and concatenated into one flat wavelet tree to answer suffix rank queries while building failure links. Scanning the text uses a single sliding-window Fenwick tree (binary indexed tree) whose active window always matches the current trie state's depth, so every text element enters and leaves the tree at most once.

Comparing every suffix with every pattern costs O(|S| * total pattern length), while the automaton plus Fenwick window runs in O((|S| + sum |T|) log max(|S|, |T|)).

Takeaway: turn order matching into rank matching, build failure links with one flat pattern wavelet tree, and scan the text with one sliding Fenwick tree.

## Why It Works

1. Two equal-length sequences match when their rank lists match, because ranks encode every pairwise comparison.
2. Compressing each pattern independently to `0 .. len - 1` keeps the shared wavelet tree height at most `ceil(log2(max |T|))`.
3. Concatenating all compressed patterns into one flat wavelet tree answers `countLess(left, right, value)` for any pattern suffix without per-pattern allocations.
4. A failure link points to the longest proper suffix of a rank list that is also a trie prefix; `trieTerminalLink` caches the nearest terminal ancestor.
5. During the text scan, `windowStart` tracks `textIndex - trieDepth[stateNode]`; failure jumps strictly decrease depth and advance `windowStart`, so each text element is added and removed from `textFenwick` at most once.
6. Whenever `trieTerminalLink[stateNode] != -1`, a pattern matches the suffix ending at `textIndex + 1`.

| term | meaning |
|---|---|
| `patCompressed` | concatenated per-pattern compressed ranks |
| `patPrefixRank` | count of smaller earlier elements inside each pattern |
| `FlatWavelet` | single flat wavelet tree over all patterns |
| `EdgeHashTable` | O(1) open-addressed map from `(node, label)` to child node |
| `Fenwick` | binary indexed tree for sliding-window rank queries |
| `trieTerminalLink` | nearest terminal node on a failure chain |
| `stateNode` | longest matched trie prefix at the current text position |

A worked example comes from the second sample test:

```
text [3 1 2] has ranks [0 0 1]
pattern [4 5] has ranks [0 1], pattern [10 1] has ranks [0 0]
prefix 2 suffix ranks [0 0] matches the second pattern
prefix 3 suffix ranks [0 1] matches the first pattern
```

The traced suffixes give output lines 2 and 3.

## Code

**Buffered IO and flat wavelet tree.** Fast `fread`/`fwrite` buffers handle input and output, and one flat wavelet tree covers all concatenated patterns.

```cpp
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
```

Storing all levels in one contiguous `prefixOnes` vector avoids per-pattern allocations.

**Trie edge table, Fenwick tree, and coordinate compression.** Open addressing gives O(1) trie transitions, and `Fenwick` handles sliding-window rank queries.

```cpp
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
```

A load factor under 25% keeps every `EdgeHashTable` probe short.

**Aho-Corasick build and sliding-window text scan.** Failure links query `patternWavelet`, and the text scan maintains a single sliding window in `textFenwick`.

```cpp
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
```

Advancing `windowStart` whenever `stateNode` falls back keeps `textFenwick` aligned with the active suffix length.

## Complexity

Let `N` be the text length (up to 400000) and `P` be the total pattern length (up to 100000).

| phase | time | space |
|---|---|---|
| pattern compression and wavelet build | O(P log max |T|) | O(P log max |T|) |
| Aho-Corasick failure links | O(P log max |T|) | O(P) |
| text compression and Fenwick scan | O(N log N) | O(N) |
| total | O(N log N + P log max |T|) | O(N + P log max |T|) |

Naive suffix matching takes O(N * P), whereas the sliding Fenwick tree and flat pattern wavelet tree stay within a few megabytes and well under one second.

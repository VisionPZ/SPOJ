# MINTRIAN — Minimal Triangulations of Graphs (SPOJ)

<https://www.spoj.com/problems/MINTRIAN/>

## Problem

Decide whether each given graph is chordal, meaning every cycle of four or more vertices has a shortcut edge. Print `YES` for chordal graphs and `NO` otherwise.

Each test starts with a header line `n=N,m=M`. The next line lists the stated number of edges as `{u,v}` pairs. Input ends after `t` graphs.

| item | bound |
|---|---|
| test cases t | 1 to 200 |
| vertices n | up to about 1000 |
| edges m | up to about 80000 per graph |
| total edges | up to about 530000 |
| judge limit | 6919 ms, 1536 MB |

Sample input:

```
2
n=6,m=4
{0,1} {2,3} {3,4} {3,5} 
n=6,m=7
{0,3} {1,2} {1,3} {2,4} {2,5} {3,4} {3,5} 
```

Sample output:

```
YES
NO
```

## Idea

Think of peeling vertices off the graph one at a time. A graph is chordal exactly when this peeling can run to the end while every removed vertex has neighbours that already form a clique.

Maximum cardinality search finds such a peeling order. Every step takes the remaining vertex with the largest count of already removed neighbours. A bucket list holds the vertices for each count, so one step costs constant time plus the work on the removed vertex's edges.

The check then walks the order once more. For each vertex it tests the neighbourhood of vertices removed before it against a bit matrix of edges. A single missing edge inside that neighbourhood rejects the graph.

Cost: one bucket pass and one bit pass, O(n + m * ceil(n / 64)) time per graph.

## Why It Works

1. A graph is chordal exactly when it has a perfect elimination order: an order where each vertex's neighbours that come later form a clique.
2. For a chordal graph, the reverse of any maximum cardinality search order is a perfect elimination order.
3. The program therefore tests the reverse order directly: it checks the neighbours removed before each vertex.
4. One bit row holds that earlier neighbourhood, so each neighbour test is a word comparison, not a scan.
5. A missing edge inside one earlier neighbourhood proves a chordless cycle, so the answer is `NO`.

| name | meaning |
|---|---|
| `edgeWords` | flat bit matrix of edge presence |
| `neighbors` | adjacency lists |
| `weight` | count of already removed neighbours |
| `buckets` | remaining vertices grouped by `weight` |
| `order` | removal sequence |
| `rankOf` | removal step of each vertex |
| `earlierWords` | scratch bit row for one earlier neighbourhood |

A worked trace follows for the four-cycle `0-1-2-3-0`.

```
buckets give the order 3, 0, 1, 2
last vertex 2 has earlier neighbours 1 and 3
edge {1,3} is missing
answer NO
```

The missing edge is the chord that a chordal graph would need at that step.

## Code

**Input and scanner.** One buffer holds the whole input, and one cursor reads past labels, braces and commas.

```cpp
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
```

**Output buffer.** Answers collect in a 128 KiB block and leave in one write per block.

```cpp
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
```

**Edge storage.** A bit matrix answers edge queries, and the lists drive the search. Repeated edges, reversed duplicates and self loops enter once or not at all.

```cpp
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
```

The matrix row for a vertex holds one bit per neighbour, packed into `uint64_t` words.

**Building the order.** Each step takes the highest bucket that still holds a vertex.

```cpp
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
```

A vertex enters a new bucket whenever its `weight` grows, so the highest non-empty bucket always holds the current maximum.

**Clique check.** The earlier neighbourhood of a vertex lives in one scratch row. Every earlier neighbour must carry the whole row minus its own bit.

```cpp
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
```

Vertices without earlier neighbours need no test. The scratch row is cleared through the same list after each step.

**Test loop.** Each graph adds one answer line.

```cpp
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
```

The cursor advances through every edge, including repeated and self edges, so the next header starts at the expected place.

## Complexity

The search and the clique check dominate.

| phase | time | space |
|---|---|---|
| input read | one pass over the bytes | whole input buffer |
| edge storage | O(n + m) | bit matrix and lists |
| maximum cardinality search | O(n + m) | scores, order, buckets |
| clique check | O(m * ceil(n / 64)) | one scratch bit row |
| output | one write per block | 128 KiB buffer |

| measure | Big O |
|---|---|
| time per graph | O(n + m * ceil(n / 64)) |
| space per graph | O(n * ceil(n / 64) + m) |

With n at most 1000 the word count stays at 16, so the bit pass costs a small constant per edge. A full legal input of 530000 edges stays well inside the judge limit, and the search never stores an n by n table of machine words.

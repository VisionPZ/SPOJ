# WORDRING — Word Rings (SPOJ)

<https://www.spoj.com/problems/WORDRING/>

## Problem

The input holds words in blocks. A ring places a subset of the words in a circle so that the last two letters of every word equal the first two letters of the next word, and the last word also matches the first. Each word is used at most once.

For one block, report the largest average word length over all rings. A single word forms a ring only when its first two letters equal its last two letters. A one-letter word has no two-letter ends, so it never joins a ring. Every block is independent, and a word count of 0 ends the input.

| item | bound |
| --- | --- |
| words in a block | 1 to 100000 |
| word length | 1 to 1000 |
| two-letter pairs | 26 times 26 = 676 |
| time limit | 3000 ms |
| memory limit | 1536 MB |

Print one line per block with the average cut to two decimals, or `No solution.` when the block has no ring.

Sample input:

```text
3
intercommunicational
alkylbenzenesulfonate
tetraiodophenolphthalein
0
```

Sample output:

```text
21.66
```

The ring uses word lengths 20, 21 and 24. The total 65 over three words is 21.666..., and the sample cuts it to 21.66.

## Idea

Treat each two-letter pair as a vertex. A word of length at least 2 is a directed edge from its first pair to its last pair, and the edge weight is the word length. A ring is a directed cycle, and its average is the cycle weight divided by the number of edges. The task is the maximum mean cycle.

Many words can connect the same ordered pair. Keeping only the longest word for each ordered pair is safe: a cycle that uses a shorter parallel word gains weight on the same edge count when it uses the longest one. The graph then has at most one edge per ordered pair and at most 676 vertices.

Karp's algorithm finds the maximum mean cycle from walk scores. Row zero gives score zero to every vertex. Row k holds the heaviest walk of exactly k edges ending at each vertex. With U vertices, the answer is the largest over vertices of the smallest slope between row U and an earlier row.

## Why It Works

1. A word of length at least 2 becomes an edge from its first pair to its last pair, weighted by the word length.
2. A one-letter word has no two-letter endpoint, so it creates no edge.
3. A ring is exactly a directed cycle, and its average is total weight divided by edge count.
4. Row zero sets `scoreTable` to zero for every vertex, so a walk may start anywhere.
5. Row k keeps the heaviest walk of exactly k edges that ends at each vertex.
6. A parallel edge with a shorter word never helps a cycle, because the longest word gives the same edge count with more weight.
7. With U vertices, every U-edge walk that ends at a vertex repeats a vertex, so it contains a cycle.
8. The slope between row U and an earlier row measures that cycle. The smallest slope per vertex is its tightest bound, and the largest bound over all vertices is the maximum mean cycle.
9. When no vertex has a U-edge walk, the block has no cycle, so the answer is `No solution.`

Terms:

| term | meaning |
| --- | --- |
| `vertexCount` | distinct letter pairs in the block, at most 676 |
| `scoreTable` | best walk weight for every length and endpoint |
| `bestAverage` | largest cycle mean found over all endpoints |
| `candidateAverage` | long score minus short score, divided by the length gap |

The sample trace:

```text
in -> al  weight 20
al -> te  weight 21
te -> in  weight 24
cycle total 65 over 3 words -> 21.666...
```

The ring closes after three words, so 65 divided by 3 prints as 21.66. A block holding only the word `a` has no edge and prints `No solution.`

## Code

**Input reader and number writer.** The whole standard input is read once, and the answer is written through a single text buffer.

```cpp
static string readAllInput() {
  string data;
  data.reserve(1 << 20);
  char chunk[1 << 16];
  size_t got;
  while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static int bestPairLength[pairVertexCount * pairVertexCount];
static int compactIndex[pairVertexCount];
static vector<int> scoreTable;
static string outputText;

static void appendNumberPair(long long scaledValue) {
  char digits[32];
  int at = 0;
  long long wholePart = scaledValue / 100;
  int fractionPart = (int)(scaledValue % 100);
  if (wholePart == 0) {
    digits[at++] = '0';
  } else {
    char reversed[24];
    int count = 0;
    while (wholePart > 0) {
      reversed[count++] = (char)('0' + (int)(wholePart % 10));
      wholePart /= 10;
    }
    while (count > 0) {
      digits[at++] = reversed[--count];
    }
  }
  digits[at++] = '.';
  digits[at++] = (char)('0' + fractionPart / 10);
  digits[at++] = (char)('0' + fractionPart % 10);
  outputText.append(digits, at);
  outputText.push_back('\n');
}
```

**Scan, deduplicate and compact.** Every word becomes one edge, and only the longest word per ordered pair is kept.

```cpp
int main() {
  string data = readAllInput();
  size_t scanPos = 0;
  size_t dataLength = data.size();
  outputText.reserve(1 << 20);
  while (true) {
    while (scanPos < dataLength && (data[scanPos] < '0' || data[scanPos] > '9')) {
      ++scanPos;
    }
    if (scanPos >= dataLength) {
      break;
    }
    int wordCount = 0;
    while (scanPos < dataLength && data[scanPos] >= '0' && data[scanPos] <= '9') {
      wordCount = wordCount * 10 + (data[scanPos] - '0');
      ++scanPos;
    }
    if (wordCount == 0) {
      break;
    }
    vector<int> touchedPairs;
    touchedPairs.reserve(wordCount < 1024 ? wordCount : 1024);
    for (int wordIndex = 0; wordIndex < wordCount; ++wordIndex) {
      while (scanPos < dataLength && data[scanPos] <= ' ') {
        ++scanPos;
      }
      size_t wordStart = scanPos;
      while (scanPos < dataLength && data[scanPos] > ' ') {
        ++scanPos;
      }
      size_t wordLength = scanPos - wordStart;
      if (wordLength < 2) {
        continue;
      }
      int sourceCode = (data[wordStart] - letterBase) * alphabetSize +
                       (data[wordStart + 1] - letterBase);
      int targetCode = (data[scanPos - 2] - letterBase) * alphabetSize +
                       (data[scanPos - 1] - letterBase);
      int pairKey = sourceCode * pairVertexCount + targetCode;
      if (bestPairLength[pairKey] < (int)wordLength) {
        if (bestPairLength[pairKey] == 0) {
          touchedPairs.push_back(pairKey);
        }
        bestPairLength[pairKey] = (int)wordLength;
      }
    }
    if (touchedPairs.empty()) {
      outputText.append("No solution.\n");
      continue;
    }
    vector<WeightedEdge> edges;
    edges.reserve(touchedPairs.size());
    vector<int> touchedVertices;
    touchedVertices.reserve(pairVertexCount);
    int vertexCount = 0;
    for (int vertex = 0; vertex < pairVertexCount; ++vertex) {
      compactIndex[vertex] = -1;
    }
    for (size_t touched = 0; touched < touchedPairs.size(); ++touched) {
      int pairKey = touchedPairs[touched];
      int sourceCode = pairKey / pairVertexCount;
      int targetCode = pairKey % pairVertexCount;
      int edgeWeight = bestPairLength[pairKey];
      bestPairLength[pairKey] = 0;
      if (compactIndex[sourceCode] < 0) {
        compactIndex[sourceCode] = vertexCount++;
        touchedVertices.push_back(sourceCode);
      }
      if (compactIndex[targetCode] < 0) {
        compactIndex[targetCode] = vertexCount++;
        touchedVertices.push_back(targetCode);
      }
      edges.push_back({compactIndex[sourceCode], compactIndex[targetCode], edgeWeight});
    }
    for (size_t touched = 0; touched < touchedVertices.size(); ++touched) {
      compactIndex[touchedVertices[touched]] = -1;
    }
    size_t tableSize = (size_t)(vertexCount + 1) * (size_t)vertexCount;
    if (scoreTable.size() < tableSize) {
      scoreTable.resize(tableSize);
    }
    int* table = scoreTable.data();
    for (int vertex = 0; vertex < vertexCount; ++vertex) {
      table[vertex] = 0;
    }
```

**Walk scores and cycle mean.** Each round extends every reachable walk by one edge, then the slope scan extracts the maximum mean.

```cpp
    for (int step = 1; step <= vertexCount; ++step) {
      int* currentRow = table + (size_t)step * vertexCount;
      for (int vertex = 0; vertex < vertexCount; ++vertex) {
        currentRow[vertex] = unreachableScore;
      }
    }
    for (int step = 1; step <= vertexCount; ++step) {
      const int* previousRow = table + (size_t)(step - 1) * vertexCount;
      int* currentRow = table + (size_t)step * vertexCount;
      for (size_t edgeIndex = 0; edgeIndex < edges.size(); ++edgeIndex) {
        const WeightedEdge& edge = edges[edgeIndex];
        int previousScore = previousRow[edge.sourceVertex];
        if (previousScore == unreachableScore) {
          continue;
        }
        int candidate = previousScore + edge.edgeWeight;
        if (candidate > currentRow[edge.targetVertex]) {
          currentRow[edge.targetVertex] = candidate;
        }
      }
    }
    const int* finalRow = table + (size_t)vertexCount * vertexCount;
    long double bestAverage = -1.0e30L;
    bool foundRing = false;
    for (int vertex = 0; vertex < vertexCount; ++vertex) {
      int finalScore = finalRow[vertex];
      if (finalScore == unreachableScore) {
        continue;
      }
      long double vertexBest = 1.0e30L;
      for (int earlierStep = 0; earlierStep < vertexCount; ++earlierStep) {
        int earlierScore = table[(size_t)earlierStep * vertexCount + vertex];
        if (earlierScore == unreachableScore) {
          continue;
        }
        long double candidateAverage =
            (long double)(finalScore - earlierScore) / (long double)(vertexCount - earlierStep);
        if (candidateAverage < vertexBest) {
          vertexBest = candidateAverage;
        }
      }
      if (vertexBest > bestAverage) {
        bestAverage = vertexBest;
        foundRing = true;
      }
    }
    if (!foundRing) {
      outputText.append("No solution.\n");
    } else {
      long long scaledValue = (long long)(bestAverage * 100.0L + 1.0e-6L);
      appendNumberPair(scaledValue);
    }
  }
  fwrite(outputText.data(), 1, outputText.size(), stdout);
  return 0;
}
```

## Complexity

| phase | time | space |
| --- | --- | --- |
| input read | one pass over the bytes | one input string |
| edge build | one edge per word | one length table of 676 times 676 |
| walk relaxation | U rounds over all distinct edges | (U + 1) times U integers |
| slope extraction | U checks per used pair | none beyond the score table |

| measure | Big O |
| --- | --- |
| time | O(U * E) per block, with U at most 676 and E at most the word count |
| space | O(676 * U + input size) |

The score table holds at most 457652 integers and is reused across blocks. The fixed 26-letter alphabet keeps U at or below 676. A cycle enumeration would be exponential, while the walk table stays linear in the number of distinct ordered pairs.

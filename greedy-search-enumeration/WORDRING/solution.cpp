#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

using std::string;
using std::vector;

struct WeightedEdge {
  int sourceVertex;
  int targetVertex;
  int edgeWeight;
};

static const int letterBase = 97;
static const int alphabetSize = 26;
static const int pairVertexCount = alphabetSize * alphabetSize;
static const int unreachableScore = -1000000000;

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

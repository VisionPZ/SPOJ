#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>

namespace {

const int flushBlockBytes = 1 << 17;
const int tableStride = 128;
const int64_t unreachableArea = 1000000000000000000LL;

char* inputBuffer = nullptr;
size_t inputLength = 0;
size_t inputCapacity = 0;
size_t scanPos = 0;

char outputBuffer[flushBlockBytes];
int outputLength = 0;

int64_t vertexXs[tableStride];
int64_t vertexYs[tableStride];
int64_t edgeMinXs[tableStride];
int64_t edgeMaxXs[tableStride];
int64_t edgeMinYs[tableStride];
int64_t edgeMaxYs[tableStride];
bool chordIsLegal[tableStride][tableStride];
int64_t bestMaxAreas[tableStride][tableStride];

void readWholeInput() {
  inputCapacity = 1 << 16;
  inputBuffer = static_cast<char*>(std::malloc(inputCapacity));
  for (;;) {
    if (inputLength == inputCapacity) {
      inputCapacity *= 2;
      inputBuffer = static_cast<char*>(std::realloc(inputBuffer, inputCapacity));
    }
    size_t got = std::fread(inputBuffer + inputLength, 1, inputCapacity - inputLength, stdin);
    if (got == 0) break;
    inputLength += got;
  }
}

int64_t nextInteger() {
  while (scanPos < inputLength) {
    char current = inputBuffer[scanPos];
    if ((current >= '0' && current <= '9') || current == '-') break;
    ++scanPos;
  }
  bool isNegative = false;
  if (scanPos < inputLength && inputBuffer[scanPos] == '-') {
    isNegative = true;
    ++scanPos;
  }
  int64_t value = 0;
  while (scanPos < inputLength) {
    char current = inputBuffer[scanPos];
    if (current < '0' || current > '9') break;
    value = value * 10 + (current - '0');
    ++scanPos;
  }
  return isNegative ? -value : value;
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void appendNumber(int64_t value) {
  char digits[24];
  int digitCount = 0;
  if (value == 0) digits[digitCount++] = '0';
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  if (outputLength + digitCount + 3 > flushBlockBytes) flushOutput();
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
}

void appendLine(int64_t doubledArea) {
  appendNumber(doubledArea / 2);
  outputBuffer[outputLength++] = '.';
  outputBuffer[outputLength++] = (doubledArea % 2 == 0) ? '0' : '5';
  outputBuffer[outputLength++] = '\n';
}

inline int64_t orientationValue(int64_t firstX, int64_t firstY, int64_t secondX, int64_t secondY,
                                int64_t thirdX, int64_t thirdY) {
  return (secondX - firstX) * (thirdY - firstY) - (secondY - firstY) * (thirdX - firstX);
}

inline bool pointOnSegment(int64_t firstX, int64_t firstY, int64_t secondX, int64_t secondY,
                           int64_t pointX, int64_t pointY) {
  if (orientationValue(firstX, firstY, secondX, secondY, pointX, pointY) != 0) return false;
  return pointX >= (firstX < secondX ? firstX : secondX) &&
         pointX <= (firstX > secondX ? firstX : secondX) &&
         pointY >= (firstY < secondY ? firstY : secondY) &&
         pointY <= (firstY > secondY ? firstY : secondY);
}

inline bool segmentsIntersect(int64_t firstX, int64_t firstY, int64_t secondX, int64_t secondY,
                              int64_t thirdX, int64_t thirdY, int64_t fourthX, int64_t fourthY) {
  int64_t firstSide = orientationValue(firstX, firstY, secondX, secondY, thirdX, thirdY);
  int64_t secondSide = orientationValue(firstX, firstY, secondX, secondY, fourthX, fourthY);
  if ((firstSide > 0 && secondSide > 0) || (firstSide < 0 && secondSide < 0)) return false;
  int64_t thirdSide = orientationValue(thirdX, thirdY, fourthX, fourthY, firstX, firstY);
  int64_t fourthSide = orientationValue(thirdX, thirdY, fourthX, fourthY, secondX, secondY);
  if ((thirdSide > 0 && fourthSide > 0) || (thirdSide < 0 && fourthSide < 0)) return false;
  if (firstSide != 0 && secondSide != 0 && thirdSide != 0 && fourthSide != 0) return true;
  if (firstSide == 0 && pointOnSegment(firstX, firstY, secondX, secondY, thirdX, thirdY)) return true;
  if (secondSide == 0 && pointOnSegment(firstX, firstY, secondX, secondY, fourthX, fourthY)) return true;
  if (thirdSide == 0 && pointOnSegment(thirdX, thirdY, fourthX, fourthY, firstX, firstY)) return true;
  if (fourthSide == 0 && pointOnSegment(thirdX, thirdY, fourthX, fourthY, secondX, secondY)) return true;
  return false;
}

inline int previousVertexOf(int vertexCount, int vertexIndex) {
  return vertexIndex == 0 ? vertexCount - 1 : vertexIndex - 1;
}

inline int nextVertexAfter(int vertexCount, int vertexIndex) {
  int nextVertex = vertexIndex + 1;
  return nextVertex == vertexCount ? 0 : nextVertex;
}

bool chordLeavesIntoInterior(int vertexCount, int fromVertex, int targetVertex) {
  int previousVertex = previousVertexOf(vertexCount, fromVertex);
  int nextVertex = nextVertexAfter(vertexCount, fromVertex);
  int64_t turnValue = orientationValue(
      vertexXs[previousVertex], vertexYs[previousVertex],
      vertexXs[fromVertex], vertexYs[fromVertex],
      vertexXs[nextVertex], vertexYs[nextVertex]);
  int64_t nextSide = orientationValue(
      vertexXs[fromVertex], vertexYs[fromVertex],
      vertexXs[nextVertex], vertexYs[nextVertex],
      vertexXs[targetVertex], vertexYs[targetVertex]);
  int64_t previousSide = orientationValue(
      vertexXs[previousVertex], vertexYs[previousVertex],
      vertexXs[fromVertex], vertexYs[fromVertex],
      vertexXs[targetVertex], vertexYs[targetVertex]);
  if (turnValue > 0) return nextSide > 0 && previousSide > 0;
  if (turnValue < 0) return nextSide >= 0 || previousSide >= 0;
  return previousSide > 0;
}

bool chordIsLegalTest(int vertexCount, int firstVertex, int secondVertex) {
  int nextAfterFirst = nextVertexAfter(vertexCount, firstVertex);
  int nextAfterSecond = nextVertexAfter(vertexCount, secondVertex);
  if (nextAfterFirst == secondVertex || nextAfterSecond == firstVertex) return true;
  int64_t firstX = vertexXs[firstVertex];
  int64_t firstY = vertexYs[firstVertex];
  int64_t secondX = vertexXs[secondVertex];
  int64_t secondY = vertexYs[secondVertex];
  int forwardSpan = secondVertex - firstVertex;
  if (forwardSpan == 2 || forwardSpan == vertexCount - 2) {
    int middleVertex = nextAfterFirst;
    if (pointOnSegment(firstX, firstY, secondX, secondY,
                       vertexXs[middleVertex], vertexYs[middleVertex])) return false;
  }
  int64_t chordMinX = firstX < secondX ? firstX : secondX;
  int64_t chordMaxX = firstX > secondX ? firstX : secondX;
  int64_t chordMinY = firstY < secondY ? firstY : secondY;
  int64_t chordMaxY = firstY > secondY ? firstY : secondY;
  for (int edgeStart = 0; edgeStart < vertexCount; ++edgeStart) {
    if (edgeStart == firstVertex || edgeStart == secondVertex) continue;
    int edgeEnd = nextVertexAfter(vertexCount, edgeStart);
    if (edgeEnd == firstVertex || edgeEnd == secondVertex) continue;
    if (edgeMaxXs[edgeStart] < chordMinX || edgeMinXs[edgeStart] > chordMaxX) continue;
    if (edgeMaxYs[edgeStart] < chordMinY || edgeMinYs[edgeStart] > chordMaxY) continue;
    if (segmentsIntersect(firstX, firstY, secondX, secondY,
                          vertexXs[edgeStart], vertexYs[edgeStart],
                          vertexXs[edgeEnd], vertexYs[edgeEnd])) return false;
  }
  return chordLeavesIntoInterior(vertexCount, firstVertex, secondVertex) &&
         chordLeavesIntoInterior(vertexCount, secondVertex, firstVertex);
}

inline int64_t doubledTriangleArea(int firstVertex, int secondVertex, int thirdVertex) {
  int64_t crossProduct = orientationValue(vertexXs[firstVertex], vertexYs[firstVertex],
                                          vertexXs[secondVertex], vertexYs[secondVertex],
                                          vertexXs[thirdVertex], vertexYs[thirdVertex]);
  return crossProduct < 0 ? -crossProduct : crossProduct;
}

void solveScenario(int vertexCount) {
  int64_t signedArea2 = 0;
  for (int vertexIndex = 0; vertexIndex < vertexCount; ++vertexIndex) {
    int nextVertex = vertexIndex + 1;
    if (nextVertex == vertexCount) nextVertex = 0;
    signedArea2 += vertexXs[vertexIndex] * vertexYs[nextVertex] -
                  vertexXs[nextVertex] * vertexYs[vertexIndex];
  }
  if (signedArea2 < 0) {
    for (int leftIndex = 0, rightIndex = vertexCount - 1; leftIndex < rightIndex;
         ++leftIndex, --rightIndex) {
      int64_t swapValue = vertexXs[leftIndex];
      vertexXs[leftIndex] = vertexXs[rightIndex];
      vertexXs[rightIndex] = swapValue;
      swapValue = vertexYs[leftIndex];
      vertexYs[leftIndex] = vertexYs[rightIndex];
      vertexYs[rightIndex] = swapValue;
    }
  }
  bool isStrictlyConvex = true;
  for (int vertexIndex = 0; vertexIndex < vertexCount; ++vertexIndex) {
    int nextVertex = vertexIndex + 1;
    if (nextVertex == vertexCount) nextVertex = 0;
    int followingVertex = nextVertex + 1;
    if (followingVertex == vertexCount) followingVertex = 0;
    if (orientationValue(vertexXs[vertexIndex], vertexYs[vertexIndex],
                         vertexXs[nextVertex], vertexYs[nextVertex],
                         vertexXs[followingVertex], vertexYs[followingVertex]) <= 0)
      isStrictlyConvex = false;
    edgeMinXs[vertexIndex] = vertexXs[vertexIndex] < vertexXs[nextVertex]
                                 ? vertexXs[vertexIndex] : vertexXs[nextVertex];
    edgeMaxXs[vertexIndex] = vertexXs[vertexIndex] > vertexXs[nextVertex]
                                 ? vertexXs[vertexIndex] : vertexXs[nextVertex];
    edgeMinYs[vertexIndex] = vertexYs[vertexIndex] < vertexYs[nextVertex]
                                 ? vertexYs[vertexIndex] : vertexYs[nextVertex];
    edgeMaxYs[vertexIndex] = vertexYs[vertexIndex] > vertexYs[nextVertex]
                                 ? vertexYs[vertexIndex] : vertexYs[nextVertex];
  }
  for (int firstVertex = 0; firstVertex < vertexCount; ++firstVertex) {
    for (int secondVertex = firstVertex + 1; secondVertex < vertexCount; ++secondVertex) {
      chordIsLegal[firstVertex][secondVertex] = isStrictlyConvex
          ? true
          : chordIsLegalTest(vertexCount, firstVertex, secondVertex);
    }
  }
  for (int firstVertex = 0; firstVertex < vertexCount; ++firstVertex) {
    for (int secondVertex = firstVertex + 1; secondVertex < vertexCount; ++secondVertex) {
      bestMaxAreas[firstVertex][secondVertex] = unreachableArea;
    }
  }
  for (int leftVertex = 0; leftVertex + 1 < vertexCount; ++leftVertex) {
    bestMaxAreas[leftVertex][leftVertex + 1] = 0;
  }
  for (int spanLength = 2; spanLength < vertexCount; ++spanLength) {
    for (int leftVertex = 0; leftVertex + spanLength < vertexCount; ++leftVertex) {
      int rightVertex = leftVertex + spanLength;
      if (!chordIsLegal[leftVertex][rightVertex]) continue;
      int64_t smallestMaximum = unreachableArea;
      for (int splitVertex = leftVertex + 1; splitVertex < rightVertex; ++splitVertex) {
        if (!chordIsLegal[leftVertex][splitVertex]) continue;
        if (!chordIsLegal[splitVertex][rightVertex]) continue;
        int64_t candidate = doubledTriangleArea(leftVertex, splitVertex, rightVertex);
        if (bestMaxAreas[leftVertex][splitVertex] > candidate)
          candidate = bestMaxAreas[leftVertex][splitVertex];
        if (bestMaxAreas[splitVertex][rightVertex] > candidate)
          candidate = bestMaxAreas[splitVertex][rightVertex];
        if (candidate < smallestMaximum) smallestMaximum = candidate;
      }
      bestMaxAreas[leftVertex][rightVertex] = smallestMaximum;
    }
  }
  appendLine(bestMaxAreas[0][vertexCount - 1]);
}

}

int main() {
  readWholeInput();
  int64_t scenarioCount = nextInteger();
  for (int64_t scenarioIndex = 0; scenarioIndex < scenarioCount; ++scenarioIndex) {
    int vertexCount = static_cast<int>(nextInteger());
    for (int vertexIndex = 0; vertexIndex < vertexCount; ++vertexIndex) {
      vertexXs[vertexIndex] = nextInteger();
      vertexYs[vertexIndex] = nextInteger();
    }
    solveScenario(vertexCount);
  }
  flushOutput();
  return 0;
}

# EAGLE1 — Eagle and Dogs (SPOJ)

<https://www.spoj.com/problems/EAGLE1/>

## Problem

A weighted tree describes intersections joined by roads, and each road carries a number of dogs. Eagle starts at one intersection and walks without reusing a road. Report the largest number of dogs he can see on a walk from each start.

The walk is a simple path, because a tree has one route between any two nodes. The score of a path is the sum of its road weights. The task asks for the largest weighted distance from each node.

The first line gives the test count T. Each test case gives n, then n - 1 triples u, v, d. Print n space-separated values per case.

| item | bound |
|---|---|
| test count T | 1 to 10 |
| intersections n | 2 to 100000 |
| dogs per road d | 1 to 10^9 |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
1
4
1 2 3
3 2 4
3 4 5
```

Sample output:

```
12 9 7 12
```

## Idea

The longest road in a tree has two ends, and every best walk finishes at one of them. Find those two ends once, then read every answer from a pair of distance arrays.

The two ends are the diameter endpoints. Three breadth-first passes find them. One pass from node 1 gives endpoint A. A pass from A gives endpoint B and the distances from A. A pass from B gives the distances from B.

For each node the answer is the larger of its two endpoint distances. Each pass visits every node and edge once, so a case with n nodes costs O(n) time.

A direct method would run a full traversal from every start, which costs O(n^2) time. That shape is too slow when n is 100000.

## Why It Works

1. Eagle never reuses a road, so his walk in a tree is one simple path.
2. The score of that walk is the sum of the road weights on the path.
3. The answer for a start is its largest weighted distance to any node.
4. In a tree with positive weights, a farthest node from any start is a diameter endpoint.
5. A path from any node to its farthest node ends at one of the two diameter endpoints.

The first pass starts at node 1 and returns endpoint A. The second pass starts at A, returns endpoint B, and stores the distances from A. The diameter is the path from A to B, so both ends are known.

| term | meaning |
|---|---|
| endpoint A | farthest node from node 1 |
| endpoint B | farthest node from endpoint A |
| `distanceFromFirst` | distance from endpoint A to each node |
| `distanceFromSecond` | distance from endpoint B to each node |
| answer at node v | the larger of the two stored distances at v |

The rule follows from fact 5: the farthest node from v is A or B, so the larger stored distance is the true maximum.

A script ran the sample tree through these steps. The first pass found endpoint 4, and the second pass found endpoint 1.

| start | distance from 4 | distance from 1 | answer |
|---|---|---|---|
| 1 | 12 | 0 | 12 |
| 2 | 9 | 3 | 9 |
| 3 | 5 | 7 | 7 |
| 4 | 0 | 12 | 12 |

The answers match the sample output. Distances use 64-bit integers, because a chain can hold about 10^14 dogs.

## Code

**Buffers and shared arrays.** One flat block holds the graph, and the output block holds 128 KiB of text. Every array is sized for the largest legal case, so no allocation happens per case.

```cpp
constexpr int kMaxNodes = 100000;
constexpr int kMaxEdges = kMaxNodes - 1;
constexpr size_t kOutputCapacity = 1u << 17;
constexpr size_t kInputBlock = 1u << 20;

char* inputData = nullptr;
size_t inputByteCount = 0;
size_t inputPosition = 0;

int edgeStart[kMaxNodes + 2];
int edgeTarget[2 * kMaxEdges];
long long edgeWeight[2 * kMaxEdges];
int firstNodeOfEdge[kMaxEdges];
int secondNodeOfEdge[kMaxEdges];
long long dogCountOfEdge[kMaxEdges];
int degreeCount[kMaxNodes + 2];
int fillPosition[kMaxNodes + 2];
long long distanceFromFirst[kMaxNodes + 1];
long long distanceFromSecond[kMaxNodes + 1];
int walkQueue[kMaxNodes + 1];
```

**Bulk input.** One read loop doubles the buffer when it fills, so the whole stream arrives in a few calls.

```cpp
void readAllInput() {
  size_t capacity = kInputBlock;
  inputData = static_cast<char*>(std::malloc(capacity));
  for (;;) {
    if (inputByteCount + kInputBlock > capacity) {
      capacity *= 2;
      inputData = static_cast<char*>(std::realloc(inputData, capacity));
    }
    size_t bytesRead = std::fread(inputData + inputByteCount, 1,
                                  capacity - inputByteCount, stdin);
    inputByteCount += bytesRead;
    if (bytesRead == 0) {
      break;
    }
  }
}
```

**Integer scanner.** One pointer walk skips spaces, tabs, carriage returns and newlines, then reads the digits. No sign branch is needed, because every input value is non-negative.

```cpp
long long nextInteger() {
  while (inputPosition < inputByteCount) {
    char symbol = inputData[inputPosition];
    if (symbol >= '0' && symbol <= '9') {
      break;
    }
    ++inputPosition;
  }
  long long value = 0;
  while (inputPosition < inputByteCount) {
    char symbol = inputData[inputPosition];
    if (symbol < '0' || symbol > '9') {
      break;
    }
    value = value * 10 + (symbol - '0');
    ++inputPosition;
  }
  return value;
}
```

**Buffered output.** Digits are written backwards into a small stack array, then copied forward into the block. A flush happens when the block fills, so memory stays flat.

```cpp
void flushOutput() {
  if (outputPosition > 0) {
    std::fwrite(outputData, 1, outputPosition, stdout);
    outputPosition = 0;
  }
}

void appendCharacter(char symbol) {
  if (outputPosition == kOutputCapacity) {
    flushOutput();
  }
  outputData[outputPosition] = symbol;
  ++outputPosition;
}

void appendInteger(long long value) {
  if (outputPosition + 24 > kOutputCapacity) {
    flushOutput();
  }
  char digitBuffer[24];
  int digitCount = 0;
  if (value == 0) {
    digitBuffer[digitCount] = '0';
    ++digitCount;
  }
  while (value > 0) {
    digitBuffer[digitCount] = static_cast<char>('0' + value % 10);
    ++digitCount;
    value /= 10;
  }
  while (digitCount > 0) {
    --digitCount;
    outputData[outputPosition] = digitBuffer[digitCount];
    ++outputPosition;
  }
}
```

**One walk.** The queue starts at `startNode`, and each visited node relaxes its unvisited neighbors. The walk returns the farthest node it reached.

```cpp
int farthestNodeFrom(int startNode, int nodeCount, long long* distances) {
  std::memset(distances, 0xFF, sizeof(long long) * (nodeCount + 1));
  int queueHead = 0;
  int queueTail = 0;
  walkQueue[queueTail] = startNode;
  ++queueTail;
  distances[startNode] = 0;
  int farthestNode = startNode;
  long long farthestDistance = 0;
  while (queueHead < queueTail) {
    int currentNode = walkQueue[queueHead];
    ++queueHead;
    long long currentNodeDistance = distances[currentNode];
    if (currentNodeDistance > farthestDistance) {
      farthestDistance = currentNodeDistance;
      farthestNode = currentNode;
    }
    for (int edgeIndex = edgeStart[currentNode];
         edgeIndex < edgeStart[currentNode + 1]; ++edgeIndex) {
      int neighborNode = edgeTarget[edgeIndex];
      if (distances[neighborNode] < 0) {
        distances[neighborNode] = currentNodeDistance + edgeWeight[edgeIndex];
        walkQueue[queueTail] = neighborNode;
        ++queueTail;
      }
    }
  }
  return farthestNode;
}
```

**Neighbor layout.** Two counting passes turn the edge list into a compressed layout. Each node owns one contiguous slice of `edgeTarget` and `edgeWeight`.

```cpp
    edgeStart[1] = 0;
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      edgeStart[nodeIndex + 1] = edgeStart[nodeIndex] + degreeCount[nodeIndex];
    }
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      fillPosition[nodeIndex] = edgeStart[nodeIndex];
    }
    for (int edgeNumber = 0; edgeNumber < edgeCount; ++edgeNumber) {
      int firstNode = firstNodeOfEdge[edgeNumber];
      int secondNode = secondNodeOfEdge[edgeNumber];
      long long dogCount = dogCountOfEdge[edgeNumber];
      int firstSlot = fillPosition[firstNode];
      int secondSlot = fillPosition[secondNode];
      edgeTarget[firstSlot] = secondNode;
      edgeWeight[firstSlot] = dogCount;
      edgeTarget[secondSlot] = firstNode;
      edgeWeight[secondSlot] = dogCount;
      ++fillPosition[firstNode];
      ++fillPosition[secondNode];
    }
```

**Driver.** Three calls fill both distance arrays, and the print loop writes the larger distance for each node.

```cpp
    int firstEndpoint = farthestNodeFrom(1, nodeCount, distanceFromFirst);
    int secondEndpoint = farthestNodeFrom(firstEndpoint, nodeCount,
                                          distanceFromFirst);
    farthestNodeFrom(secondEndpoint, nodeCount, distanceFromSecond);
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      if (nodeIndex > 1) {
        appendCharacter(' ');
      }
      long long bestDistance = distanceFromFirst[nodeIndex];
      if (distanceFromSecond[nodeIndex] > bestDistance) {
        bestDistance = distanceFromSecond[nodeIndex];
      }
      appendInteger(bestDistance);
    }
    appendCharacter('\n');
```

The second call reuses `distanceFromFirst` for the distances from endpoint A. The old values are no longer needed, because the only result carried forward is the endpoint.

## Complexity

Each edge enters the flat layout once, and each pass reads it twice, once per direction.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | one growing byte buffer |
| neighbor layout | one count pass and one fill pass | 2(n - 1) edge slots |
| three walks | three visits per node and edge | two distance arrays and one queue |
| output | one buffered number per node | one 128 KiB block |

The three walks dominate the runtime.

| measure | Big O |
|---|---|
| time per case | O(n) |
| time for all cases | O(sum of n) |
| space | O(n) |

A traversal from every start would cost O(n^2) per case. Three passes replace it, so the largest case stays linear in n.

# HCMUS20A — Magic Schools (SPOJ)

<https://www.spoj.com/problems/HCMUS20A/>

## Problem

A tree of n schools, each blue or white, each with a happiness value. Pick two different schools and take every school on the path between them. The path must hold as many blue schools as white ones. Report the largest happiness sum over all such paths.

Line 1 is n. Line 2 is a string of n characters, each `B` or `W`. Line 3 holds n happiness values. Line 4 holds n-1 numbers, and the i-th one is the parent of school i+1. At least one school of each color exists.

| item | bound |
|---|---|
| schools n | 2 to 100000 |
| colors | `B` or `W`, both present |
| happiness | -100000 to 100000 |
| parent links | `1 <= v_i <= i` |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
6
BWBBBW
6 0 3 -2 100 5
1 2 2 4 4
```

Sample output:

```
9
```

The best path visits schools 1, 2, 4, and 6.

## Idea

Balance a scale: blue weighs +1 and white weighs -1. A path holds equal colors exactly when its signed sum is zero. The task becomes the best-sum zero-balance path.

Centroid decomposition finds it. Remove the middle school of the current piece; every path either lies inside one remaining piece or passes through that school. Each split keeps the best happiness for every balance seen in earlier branches. A later branch then finds its needed partner in one lookup.

Cost per school per split: one table lookup and one adjacency scan. A school meets about log n splits, so total time is O(n log n). Checking all school pairs costs O(n^2), which is far slower on a tree of 100000 schools.

Takeaway: split at the middle school, sign the colors, and keep the best weight per balance.

## Why It Works

1. A path has equal blue and white counts exactly when its signed balance is zero.
2. Removing a centroid splits its piece. Every path is counted at the first centroid that separates its ends or lies on it.
3. For a path from the centroid to a school u, `currentBalance` and `currentWeight` include both the centroid and u.
4. Two arms from the centroid join into a path of balance `currentBalance + partnerBalance - centroidSign`.
5. Zero total balance therefore needs the partner at `centroidSign - currentBalance`.
6. The joined sum is `currentWeight + bestWeight[targetBalance] - centroidHappiness`.
7. A branch merges only after its whole scan, so the two arms never share a branch.

| term | meaning |
|---|---|
| `colorSign` | +1 for blue, -1 for white |
| `currentBalance` | signed balance from the centroid to the current school |
| `targetBalance` | partner balance that makes the joined path zero |
| `bestWeight` | best happiness at a balance over earlier branches |
| `branchWeight` | best happiness at a balance inside the current branch |
| `branchStamp` | mark that keeps branch entries separate |
| `balanceOffset` | shifts negative balances to valid indexes |
| `bestAnswer` | largest balanced path sum found |

A script trace on the sample. The first centroid is school 4, with sign +1 and happiness -2. Its table starts with balance +1 at weight -2. The branch through school 2 gives school 2 balance 0 at weight -2, then school 1 balance +1 at weight 4. That branch merges as balance 0 at -2 and balance +1 at 4. The branch through school 6 gives school 6 balance 0 at weight 3. Its partner balance is +1, the table holds 4 there, and the joined sum is 3 + 4 - (-2) = 9. That is the path 6-4-2-1, which matches the sample.

Takeaway: one arm asks for the mirrored balance, and the table answers with the best weight already seen.

## Code

**Input buffer and scanner.** One buffer holds the whole stream, and a hand scanner reads each integer.

```cpp
static inline int nextInteger() {
  while (inputPosition < inputLength) {
    char current = inputData[inputPosition];
    if ((current >= '0' && current <= '9') || current == '-') {
      break;
    }
    ++inputPosition;
  }
  int signValue = 1;
  if (inputPosition < inputLength && inputData[inputPosition] == '-') {
    signValue = -1;
    ++inputPosition;
  }
  int value = 0;
  while (inputPosition < inputLength) {
    char current = inputData[inputPosition];
    if (current < '0' || current > '9') {
      break;
    }
    value = value * 10 + (current - '0');
    ++inputPosition;
  }
  return signValue * value;
}
```

The minus branch is needed because happiness may be negative.
The scanner skips every non-digit, so spaces, tabs, and line breaks do not matter.

**Read the whole stream.** The buffer grows by doubling until the read returns zero bytes.

```cpp
  std::size_t capacity = 1u << 20;
  inputData = static_cast<char *>(std::malloc(capacity));
  inputLength = 0;
  for (;;) {
    if (inputLength == capacity) {
      capacity <<= 1;
      inputData = static_cast<char *>(std::realloc(inputData, capacity));
    }
    std::size_t received = std::fread(inputData + inputLength, 1, capacity - inputLength, stdin);
    if (received == 0) {
      break;
    }
    inputLength += received;
  }

  int schoolCount = nextInteger();
  while (inputPosition < inputLength && inputData[inputPosition] <= ' ') {
    ++inputPosition;
  }

  std::vector<std::int8_t> colorSign(schoolCount + 1);
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    colorSign[schoolIndex] = (inputData[inputPosition] == 'B') ? 1 : -1;
    ++inputPosition;
  }
```

The growth step copies the buffer about log n times, never once per byte.
Colors are read as raw characters, so no token split allocates 100000 strings.
`colorSign` stores +1 or -1 in one byte per school.

**Values and parent links.** Happiness uses 64 bits, and degree counting prepares a flat adjacency list.

```cpp
  std::vector<std::int64_t> happiness(schoolCount + 1);
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    happiness[schoolIndex] = nextInteger();
  }

  std::vector<int> parentSchool(schoolCount + 1);
  std::vector<int> neighborDegree(schoolCount + 1, 0);
  for (int childSchool = 2; childSchool <= schoolCount; ++childSchool) {
    int parentValue = nextInteger();
    parentSchool[childSchool] = parentValue;
    ++neighborDegree[parentValue];
    ++neighborDegree[childSchool];
  }
```

A path sum can reach 10^10, which does not fit a 32-bit integer.
Each road raises the degree of both of its schools once.

**Flat adjacency list.** Slice starts are fixed first, then edges fill the slices.

```cpp
  std::vector<int> adjacencyStart(schoolCount + 2, 0);
  int runningIndex = 1;
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    adjacencyStart[schoolIndex] = runningIndex;
    runningIndex += neighborDegree[schoolIndex];
  }
  adjacencyStart[schoolCount + 1] = runningIndex;

  std::vector<int> adjacencyTarget(2 * schoolCount + 2, 0);
  std::vector<int> insertionCursor(schoolCount + 2, 0);
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    insertionCursor[schoolIndex] = adjacencyStart[schoolIndex];
  }
  for (int childSchool = 2; childSchool <= schoolCount; ++childSchool) {
    int parentValue = parentSchool[childSchool];
    adjacencyTarget[insertionCursor[parentValue]++] = childSchool;
    adjacencyTarget[insertionCursor[childSchool]++] = parentValue;
  }
```

Each school owns one contiguous slice of `adjacencyTarget`.
Two directed edges per road keep the walks simple.

**Scratch arrays and balance tables.** Every buffer is allocated once at the largest size the input needs.

```cpp
  std::vector<char> isRemoved(schoolCount + 1, 0);
  std::vector<int> traversalParent(schoolCount + 1, 0);
  std::vector<int> subtreeSize(schoolCount + 1, 0);
  std::vector<int> largestChild(schoolCount + 1, 0);
  std::vector<int> nodeList(schoolCount + 2, 0);
  std::vector<int> nodeStack(schoolCount + 2, 0);
  std::vector<int> balanceStack(schoolCount + 2, 0);
  std::vector<std::int64_t> weightStack(schoolCount + 2, 0);
  std::vector<int> branchList(schoolCount + 2, 0);
  std::vector<int> touchedList(schoolCount + 2, 0);
  std::vector<int> componentStart(schoolCount + 2, 0);
  std::vector<int> componentLength(schoolCount + 2, 0);

  const int balanceOffset = schoolCount + 1;
  const int balanceTableSize = 2 * schoolCount + 3;
  std::vector<std::int64_t> bestWeight(balanceTableSize, 0);
  std::vector<std::int64_t> branchWeight(balanceTableSize, 0);
  std::vector<int> bestStamp(balanceTableSize, -1);
  std::vector<int> branchStamp(balanceTableSize, -1);
```

Balances lie in -n to n, so `balanceOffset` makes every index valid.
Stamps mark live entries, so a new centroid does not clear the whole table.

**First component.** One stack walk lists every school of the full tree in visit order.

```cpp
  int nodeCount = 0;
  int stackTop = 0;
  nodeStack[0] = 1;
  traversalParent[1] = 0;
  while (stackTop >= 0) {
    int currentSchool = nodeStack[stackTop];
    --stackTop;
    nodeList[nodeCount] = currentSchool;
    ++nodeCount;
    subtreeSize[currentSchool] = 1;
    largestChild[currentSchool] = 0;
    int edgePos = adjacencyStart[currentSchool];
    int edgeEnd = adjacencyStart[currentSchool + 1];
    while (edgePos < edgeEnd) {
      int neighborSchool = adjacencyTarget[edgePos];
      if (neighborSchool != traversalParent[currentSchool] && !isRemoved[neighborSchool]) {
        traversalParent[neighborSchool] = currentSchool;
        ++stackTop;
        nodeStack[stackTop] = neighborSchool;
      }
      ++edgePos;
    }
  }

  int decompositionTop = 0;
  componentStart[0] = 0;
  componentLength[0] = nodeCount;
```

The stack replaces recursion, so a chain of 100000 schools cannot overflow.
Visit order puts every parent before its children, which the size pass needs.

**Centroid pick.** A reversed pass computes subtree sizes and chooses the smallest largest part.

```cpp
    int centroidSchool = nodeList[startIndex];
    int bestSplit = componentTotal + 1;
    for (int reverseIndex = startIndex + componentTotal - 1; reverseIndex >= startIndex; --reverseIndex) {
      int currentSchool = nodeList[reverseIndex];
      int largestPart = componentTotal - subtreeSize[currentSchool];
      if (largestChild[currentSchool] > largestPart) {
        largestPart = largestChild[currentSchool];
      }
      if (largestPart < bestSplit) {
        bestSplit = largestPart;
        centroidSchool = currentSchool;
      }
      if (reverseIndex > startIndex) {
        int parentValue = traversalParent[currentSchool];
        subtreeSize[parentValue] += subtreeSize[currentSchool];
        if (subtreeSize[currentSchool] > largestChild[parentValue]) {
          largestChild[parentValue] = subtreeSize[currentSchool];
        }
      }
    }
```

The reversed order finishes every child before its parent adds its size.
`largestChild` is filled by the same pass, so no second edge scan is needed.

**Branch scan.** Each branch is walked once, queried against earlier branches, then merged.

```cpp
    isRemoved[centroidSchool] = 1;
    ++stampCounter;
    int centroidSign = colorSign[centroidSchool];
    std::int64_t centroidHappiness = happiness[centroidSchool];
    int centroidBalance = centroidSign + balanceOffset;
    bestWeight[centroidBalance] = centroidHappiness;
    bestStamp[centroidBalance] = stampCounter;
    int touchedCount = 1;
    touchedList[0] = centroidBalance;

    int writeIndex = startIndex;
    int centroidEdge = adjacencyStart[centroidSchool];
    int centroidEdgeEnd = adjacencyStart[centroidSchool + 1];
    while (centroidEdge < centroidEdgeEnd) {
      int branchSchool = adjacencyTarget[centroidEdge];
      ++centroidEdge;
      if (isRemoved[branchSchool]) {
        continue;
      }
      int branchStart = writeIndex;
      ++branchStampCounter;
      int branchCount = 0;
      int branchTop = 0;
      nodeStack[0] = branchSchool;
      balanceStack[0] = centroidSign + colorSign[branchSchool];
      weightStack[0] = centroidHappiness + happiness[branchSchool];
      traversalParent[branchSchool] = centroidSchool;
      while (branchTop >= 0) {
        int currentSchool = nodeStack[branchTop];
        int currentBalance = balanceStack[branchTop];
        std::int64_t currentWeight = weightStack[branchTop];
        --branchTop;
        nodeList[writeIndex] = currentSchool;
        ++writeIndex;
        subtreeSize[currentSchool] = 1;
        largestChild[currentSchool] = 0;
        int targetBalance = centroidSign - currentBalance + balanceOffset;
        if (bestStamp[targetBalance] == stampCounter) {
          std::int64_t candidateAnswer = currentWeight + bestWeight[targetBalance] - centroidHappiness;
          if (candidateAnswer > bestAnswer) {
            bestAnswer = candidateAnswer;
          }
        }
        int storageBalance = currentBalance + balanceOffset;
        if (branchStamp[storageBalance] != branchStampCounter) {
          branchStamp[storageBalance] = branchStampCounter;
          branchWeight[storageBalance] = currentWeight;
          branchList[branchCount] = storageBalance;
          ++branchCount;
        } else if (currentWeight > branchWeight[storageBalance]) {
          branchWeight[storageBalance] = currentWeight;
        }
        int edgePos = adjacencyStart[currentSchool];
        int edgeEnd = adjacencyStart[currentSchool + 1];
        while (edgePos < edgeEnd) {
          int neighborSchool = adjacencyTarget[edgePos];
          if (neighborSchool != traversalParent[currentSchool] && !isRemoved[neighborSchool]) {
            traversalParent[neighborSchool] = currentSchool;
            ++branchTop;
            nodeStack[branchTop] = neighborSchool;
            balanceStack[branchTop] = currentBalance + colorSign[neighborSchool];
            weightStack[branchTop] = currentWeight + happiness[neighborSchool];
          }
          ++edgePos;
        }
      }
```

The centroid seeds the table as its own tiny branch, so a counted path may end there.
Queries read only earlier branches, which keeps both arms in separate branches.
The branch nodes are written back into `nodeList` as the next component.

**Merge, clear, and output.** A branch joins the global table, then the touched marks reset.

```cpp
      for (int listIndex = 0; listIndex < branchCount; ++listIndex) {
        int storageBalance = branchList[listIndex];
        if (bestStamp[storageBalance] != stampCounter || branchWeight[storageBalance] > bestWeight[storageBalance]) {
          bestStamp[storageBalance] = stampCounter;
          bestWeight[storageBalance] = branchWeight[storageBalance];
          touchedList[touchedCount] = storageBalance;
          ++touchedCount;
        }
      }
      if (writeIndex > branchStart) {
        ++decompositionTop;
        componentStart[decompositionTop] = branchStart;
        componentLength[decompositionTop] = writeIndex - branchStart;
      }
    }

    for (int listIndex = 0; listIndex < touchedCount; ++listIndex) {
      bestStamp[touchedList[listIndex]] = -1;
    }
  }

  char outputBuffer[32];
  int outputLength = 0;
  std::int64_t answer = bestAnswer;
  if (answer < 0) {
    outputBuffer[outputLength++] = '-';
    answer = -answer;
  }
  char reversedDigits[24];
  int digitCount = 0;
  do {
    reversedDigits[digitCount++] = static_cast<char>('0' + answer % 10);
    answer /= 10;
  } while (answer > 0);
  while (digitCount > 0) {
    outputBuffer[outputLength++] = reversedDigits[--digitCount];
  }
  outputBuffer[outputLength++] = '\n';
  std::fwrite(outputBuffer, 1, static_cast<std::size_t>(outputLength), stdout);
  return 0;
}
```

Only touched entries are cleared, so a large table costs nothing extra.
Each surviving branch becomes a new piece of work on the stack.
The answer is formatted by hand, and one `fwrite` call prints the line.

## Complexity

Every school appears once per split, and each split halves the piece.

| phase | time | space |
|---|---|---|
| input and tree build | one pass over n | adjacency arrays |
| first component list | one pass | `nodeList` |
| centroid pick | one pass per level | `subtreeSize`, `largestChild` |
| branch scan | one pass per level | `bestWeight`, `branchWeight` |
| output | one number | `outputBuffer` |

| measure | Big O |
|---|---|
| time | O(n log n) |
| space | O(n) |

Checking all school pairs costs O(n^2) time and O(n) space.
Centroid decomposition makes every path meet at one separating school, which is the takeaway.

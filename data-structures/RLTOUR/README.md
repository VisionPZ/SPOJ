# RLTOUR — Robert Langdon & Florence (SPOJ)

<https://www.spoj.com/problems/RLTOUR/>

## Problem

Restated: you get the doll heights as a multiset and, for every place in the line, the number of earlier dolls at least as tall as the doll that ends up there. Print the height sequence that matches every count.

Doll B fits inside doll A when the height of A is at least the height of B. Equal heights can contain each other, so equal dolls are interchangeable. The height printed at each place is still forced, and the sample shows why.

Input starts with the case count T. Each case gives N, then N heights in any order, then N containment counts in line order.

Output the heights in line order, separated by spaces, one line per case.

| item | bound |
|---|---|
| cases T | 1 to 500 |
| dolls N | 1 to 500 |
| height H[i] | 1 to 1000000000 |
| judge limit | 2000 ms, 1536 MB |

Sample input:

```
2
3
12 13 14
0 0 2
3
12 14 13
0 1 0
```

Sample output:

```
13 14 12
13 12 14
```

For the first case, the last place needs the third tallest doll, which is 12 in both `13 14 12` and `14 13 12`. Place 1 then asks for the tallest doll left, which is 14, so the output is `13 14 12`.

## Idea

Fill the line from the last place to the first, like seating the tallest guests at the back of a row.

The count plus one is a rank. At place i, it names the (C[i]+1)-th tallest doll still unplaced. Pick that doll, write its height, remove it, and step one place left.

Sort the heights once, keep one counter per distinct height, and let a Fenwick tree answer each rank query. Cost: O(N log N) time and O(N) memory per case, so 500 dolls and 500 cases stay far inside 2000 ms. Trying every arrangement instead is factorial in N.

## Why It Works

1. A doll fits inside an earlier doll exactly when that earlier height is at least its own.
2. The count at place i therefore counts earlier dolls whose height is at least the height at place i.
3. The prefix ending at place i holds i+1 dolls, and doll i is one of them.
4. Doll i is at least as tall as itself, so exactly C[i]+1 dolls in that prefix are at least as tall as H[i].
5. Let g be the number of prefix dolls taller than H[i]. Then g is at most C[i], so ranks 1 to g are taller than H[i].
6. The dolls equal to H[i] fill ranks g+1 to C[i]+1, so rank C[i]+1 is a doll of height H[i].
7. The rule picks a doll of height H[i] at every place, no matter which member of an equal group the tree returns.
8. Removing that doll leaves the prefix ending at place i-1, so the same rule applies to the next place left. Induction on the place number finishes the line.

| term | meaning |
|---|---|
| `heightAtPlace` | heights read for one case, later reused for the rebuilt line |
| `containmentCount` | count of earlier dolls that contain each place |
| `groupValue` | distinct heights in increasing order |
| `groupPopulation` | number of dolls at each distinct height |
| `aliveCount` | Fenwick tree of unplaced dolls per height group |
| `rank` | count plus one for the current place |
| `fromSmallest` | rank measured from the shortest unplaced doll |
| `highestStep` | largest power of two not above the group count |

The table names the values used for one placement.

A script-traced run on the first sample case shows the forced choices:

```
given heights: [12, 13, 14]  counts: [0, 0, 2]
remaining tallest first: [14, 13, 12]
place 2: rank 3 of 3 gives 12
place 1: rank 1 of 2 gives 14
place 0: rank 1 of 1 gives 13
rebuilt line: [13, 14, 12]
recounted containers: [0, 0, 2]
```

Place 2 asks for the third tallest doll, which is 12. Place 1 then asks for the tallest doll left, which is 14, and place 0 takes 13.

## Code

**Reader.** `takeChar` refills a 64 KiB block, so stdin costs one pass. `nextInteger` skips any non-digit, accepts a sign, and returns false at end of file, which keeps a truncated file from looping.

```cpp
constexpr int readBlockBytes = 1 << 16;
constexpr int writeBlockBytes = 1 << 17;
constexpr int dollCapacity = 512;

char readBlock[readBlockBytes];
int readLength = 0;
int readPos = 0;

inline int takeChar() {
  if (readPos == readLength) {
    readLength = static_cast<int>(fread(readBlock, 1, readBlockBytes, stdin));
    readPos = 0;
    if (readLength <= 0) return -1;
  }
  return static_cast<unsigned char>(readBlock[readPos++]);
}

bool nextInteger(long long &result) {
  int ch = takeChar();
  while (ch != -1 && ch != '-' && (ch < '0' || ch > '9')) ch = takeChar();
  if (ch == -1) return false;
  bool negative = false;
  if (ch == '-') {
    negative = true;
    ch = takeChar();
    while (ch != -1 && (ch < '0' || ch > '9')) ch = takeChar();
    if (ch == -1) return false;
  }
  long long value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = takeChar();
  }
  result = negative ? -value : value;
  return true;
}
```

**Writer.** `appendCharacter` and `appendInteger` copy into a 128 KiB block, and `reserveRoom` flushes only when the next write would overflow it. No per-value allocation happens on the output path.

```cpp
char writeBlock[writeBlockBytes];
int writeLength = 0;

void flushOutput() {
  if (writeLength > 0) {
    fwrite(writeBlock, 1, static_cast<size_t>(writeLength), stdout);
    writeLength = 0;
  }
}

inline void reserveRoom(int needed) {
  if (writeLength + needed > writeBlockBytes) flushOutput();
}

void appendCharacter(char symbol) {
  reserveRoom(1);
  writeBlock[writeLength++] = symbol;
}

void appendInteger(long long value) {
  char digits[24];
  int digitCount = 0;
  if (value < 0) {
    appendCharacter('-');
    value = -value;
  }
  do {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value > 0);
  reserveRoom(digitCount);
  while (digitCount > 0) writeBlock[writeLength++] = digits[--digitCount];
}
```

**State.** Four arrays serve every case, because the statement caps the doll count at 500.

```cpp
long long heightAtPlace[dollCapacity];
long long containmentCount[dollCapacity];
long long groupValue[dollCapacity];
int groupPopulation[dollCapacity];
int aliveCount[dollCapacity + 1];
```

**Rebuild.** The scan sorts the heights, folds equal heights into one group, builds the Fenwick tree in one pass, then walks the places from right to left. `rank` is clamped to the unplaced range, `fromSmallest` flips it into a prefix target, and the tree walk returns the group that holds that doll.

```cpp
int main() {
  long long caseCount = 0;
  if (!nextInteger(caseCount)) return 0;
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    long long declaredCount = 0;
    if (!nextInteger(declaredCount)) break;
    int dollCount = 0;
    if (declaredCount > 0) {
      dollCount = declaredCount < dollCapacity
                      ? static_cast<int>(declaredCount)
                      : dollCapacity - 1;
    }
    for (int dollIndex = 0; dollIndex < dollCount; ++dollIndex) {
      long long height = 0;
      if (!nextInteger(height)) return 0;
      heightAtPlace[dollIndex] = height;
    }
    for (int place = 0; place < dollCount; ++place) {
      long long earlierContainers = 0;
      if (!nextInteger(earlierContainers)) return 0;
      containmentCount[place] = earlierContainers;
    }
    if (dollCount == 0) {
      appendCharacter('\n');
      continue;
    }
    std::sort(heightAtPlace, heightAtPlace + dollCount);
    int groupCount = 0;
    for (int dollIndex = 0; dollIndex < dollCount; ++dollIndex) {
      if (dollIndex == 0 ||
          heightAtPlace[dollIndex] != heightAtPlace[dollIndex - 1]) {
        groupValue[groupCount] = heightAtPlace[dollIndex];
        groupPopulation[groupCount] = 1;
        ++groupCount;
      } else {
        ++groupPopulation[groupCount - 1];
      }
    }
    aliveCount[0] = 0;
    for (int groupIndex = 0; groupIndex < groupCount; ++groupIndex) {
      aliveCount[groupIndex + 1] = groupPopulation[groupIndex];
    }
    for (int treeIndex = 1; treeIndex <= groupCount; ++treeIndex) {
      const int parentIndex = treeIndex + (treeIndex & -treeIndex);
      if (parentIndex <= groupCount) aliveCount[parentIndex] += aliveCount[treeIndex];
    }
    int highestStep = 1;
    while (highestStep * 2 <= groupCount) highestStep *= 2;
    int remainingCount = dollCount;
    for (int place = dollCount - 1; place >= 0; --place) {
      long long rank = containmentCount[place] + 1;
      if (rank > remainingCount) rank = remainingCount;
      if (rank < 1) rank = 1;
      const int fromSmallest = remainingCount - static_cast<int>(rank) + 1;
      int foundIndex = 0;
      int prefixCount = 0;
      for (int step = highestStep; step > 0; step >>= 1) {
        const int nextIndex = foundIndex + step;
        if (nextIndex <= groupCount &&
            prefixCount + aliveCount[nextIndex] < fromSmallest) {
          foundIndex = nextIndex;
          prefixCount += aliveCount[nextIndex];
        }
      }
      heightAtPlace[place] = groupValue[foundIndex];
      for (int updateIndex = foundIndex + 1; updateIndex <= groupCount;
           updateIndex += updateIndex & -updateIndex) {
        --aliveCount[updateIndex];
      }
      --remainingCount;
    }
    for (int place = 0; place < dollCount; ++place) {
      if (place > 0) appendCharacter(' ');
      appendInteger(heightAtPlace[place]);
    }
    appendCharacter('\n');
  }
  flushOutput();
  return 0;
}
```

Sorting and grouping run once per case. The tree walk turns `rank` into a height group, the update removes one doll from that group, and the final loop prints the rebuilt line.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | 64 KiB block |
| sort | one sort of N heights | one height array |
| group build | one pass over N heights | two group arrays |
| rebuild | N rank queries and N updates | one tree and one answer array |
| output | one pass over N heights | 128 KiB block |

The two N-sized arrays and the tree dominate memory.

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |

A scan that searches the remaining dolls at every place costs O(N squared) per case. Testing every arrangement costs O(N factorial) per case. Neither is needed at N equal to 500.

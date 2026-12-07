# OFFSTRAT — Problem Offensive Strategy (SPOJ)
<https://www.spoj.com/problems/OFFSTRAT/>

## Problem

Check whether a list of passes only moves play toward the enemy goal line and lets every listed position reach the goal. Print `Yes` for a strongly offensive strategy and `No` otherwise.

Input starts with the test count. Each test gives even field dimensions `W H`, then `M` passes with four integers `x0 y0 x1 y1`. The goal sits at `(W, H/2)`.

| item | bound |
|---|---|
| tests | up to 20 |
| width W | even, 2 to 100 |
| height H | even, 2 to 100 |
| passes M | 1 to 999999 |
| judge limit | 1238 ms, 1536 MB |

A pass may not lower the x coordinate. All pass positions must reach the goal through listed passes.

Sample input:

```
2

2 2 1
0 1 2 1

2 2 4
0 1 2 1
0 0 1 1
0 2 1 1
1 1 2 1

```

Sample output:

```
Yes
Yes
```

## Idea

View each pass as a one-way road between two sites of a small grid. The grid has at most `maximumSiteCount` sites, which is `101 * 101`. A pass from `(x0, y0)` to `(x1, y1)` is legal only when `x1 >= x0`.

Store every pass in reverse form. The array `reverseHead` holds the first pass that ends at a site, and `edgeNext` links the remaining passes that end there. The array `edgeFrom` holds the start site of each pass.

Start a breadth-first search at `goalSite`. The search follows reverse passes, so it finds every site with a forward chain of passes that ends at the goal. After the search, every site in `usedSite` must also be in `reachable`. A single illegal pass or a single stranded site answers `No`.

The field is tiny, yet the pass count is large. Flat static arrays avoid per-test heap work. Each test clears only the small site arrays, then reads `passCount` passes into the edge arrays.

## Why It Works

1. A pass is a directed edge from `startSite` to `endSite`.
2. The reverse list under `endSite` points back to `startSite`.
3. A breadth-first search from `goalSite` reaches a site exactly when a forward chain from that site ends at the goal.
4. The goal reaches itself with an empty chain, so a self-loop at the goal is valid.
5. Every used site must be reached; otherwise a listed position has no route to the goal.
6. If any pass has `endX < startX`, that pass moves play away from the goal line and the answer is `No` without a search.

| term | meaning |
|---|---|
| `rowLength` | stride used to pack a field position into one integer |
| `goalSite` | packed index of the goal point |
| `reverseHead` | first reverse pass that ends at a site |
| `usedSite` | whether a position occurs in any pass |
| `reachable` | whether a position can reach the goal |
| `queueBuffer` | packed sites waiting in the search |

For the first sample test, the pass runs from `(0, 1)` to `(2, 1)`. The end site is `goalSite`, so the reverse search reaches `(0, 1)` and every used site passes.

For the second sample test, the reverse search starts at `(2, 1)`. It reaches `(1, 1)` through the pass from `(1, 1)`, then reaches `(0, 0)` and `(0, 2)` through passes into `(1, 1)`. Every used site is reached, so the answer is `Yes`.

A trap case adds the pass `(0, 0) -> (1, 0)` beside the good pass `(0, 0) -> (2, 1)`. Site `(0, 0)` reaches the goal, but site `(1, 0)` has no route to the goal. The answer is `No`.

## Code

**Input.** One bulk read loads all of stdin. The scanner walks that buffer and uses a sentinel at the end.

```cpp
#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sys/stat.h>
#include <string>
```

**Buffers and scanner.** The site arrays stay small, while the edge arrays hold one entry per pass. The scanner accepts a leading minus sign for safety.

```cpp
static const int maximumSiteCount = 101 * 101;
static const int maximumPassCount = 1000000;

static char* inputData;
static const char* inputCursor;

static int reverseHead[maximumSiteCount];
static int edgeFrom[maximumPassCount + 1];
static int edgeNext[maximumPassCount + 1];
static bool usedSite[maximumSiteCount];
static bool reachable[maximumSiteCount];
static int queueBuffer[maximumSiteCount];

static void loadInput() {
    struct stat status;
    size_t capacity = 1u << 20;
    if (fstat(0, &status) == 0 && S_ISREG(status.st_mode) && status.st_size > 0) {
        capacity = static_cast<size_t>(status.st_size) + 1;
    }
    char* storage = static_cast<char*>(malloc(capacity + 1));
    size_t length = 0;
    for (;;) {
        if (length == capacity) {
            capacity *= 2;
            storage = static_cast<char*>(realloc(storage, capacity + 1));
        }
        size_t got = fread(storage + length, 1, capacity - length, stdin);
        if (got == 0) {
            break;
        }
        length += got;
    }
    storage[length] = '\0';
    inputData = storage;
    inputCursor = storage;
}

static inline int nextInteger() {
    const char* cursor = inputCursor;
    while (true) {
        char symbol = *cursor;
        if (symbol == '\0') {
            break;
        }
        if ((symbol >= '0' && symbol <= '9') || symbol == '-') {
            break;
        }
        ++cursor;
    }
    int sign = 1;
    if (*cursor == '-') {
        sign = -1;
        ++cursor;
    }
    int value = 0;
    while (true) {
        int digit = *cursor - '0';
        if (digit < 0 || digit > 9) {
            break;
        }
        value = value * 10 + digit;
        ++cursor;
    }
    inputCursor = cursor;
    return sign * value;
}
```

**Read, search, answer.** Each pass is stored once. The search starts at `goalSite`, then the final loop checks every used site.

```cpp
int main() {
    loadInput();
    int caseCount = nextInteger();
    std::string answer;
    answer.reserve(static_cast<size_t>(caseCount) * 4 + 4);
    for (int caseNumber = 0; caseNumber < caseCount; ++caseNumber) {
        int fieldWidth = nextInteger();
        int fieldHeight = nextInteger();
        int passCount = nextInteger();
        int rowLength = fieldHeight + 1;
        int siteCount = (fieldWidth + 1) * rowLength;
        int goalSite = fieldWidth * rowLength + fieldHeight / 2;
        memset(reverseHead, 0, static_cast<size_t>(siteCount) * sizeof(int));
        memset(usedSite, 0, static_cast<size_t>(siteCount) * sizeof(bool));
        memset(reachable, 0, static_cast<size_t>(siteCount) * sizeof(bool));
        bool strong = true;
        int edgeCount = 0;
        for (int passNumber = 0; passNumber < passCount; ++passNumber) {
            int startX = nextInteger();
            int startY = nextInteger();
            int endX = nextInteger();
            int endY = nextInteger();
            if (endX < startX) {
                strong = false;
            }
            int startSite = startX * rowLength + startY;
            int endSite = endX * rowLength + endY;
            usedSite[startSite] = true;
            usedSite[endSite] = true;
            ++edgeCount;
            edgeFrom[edgeCount] = startSite;
            edgeNext[edgeCount] = reverseHead[endSite];
            reverseHead[endSite] = edgeCount;
        }
        if (strong) {
            int queueHead = 0;
            int queueTail = 0;
            reachable[goalSite] = true;
            queueBuffer[queueTail++] = goalSite;
            while (queueHead < queueTail) {
                int currentSite = queueBuffer[queueHead++];
                for (int edgeIndex = reverseHead[currentSite]; edgeIndex != 0;
                     edgeIndex = edgeNext[edgeIndex]) {
                    int previousSite = edgeFrom[edgeIndex];
                    if (!reachable[previousSite]) {
                        reachable[previousSite] = true;
                        queueBuffer[queueTail++] = previousSite;
                    }
                }
            }
            for (int siteIndex = 0; siteIndex < siteCount; ++siteIndex) {
                if (usedSite[siteIndex] && !reachable[siteIndex]) {
                    strong = false;
                    break;
                }
            }
        }
        answer += strong ? "Yes\n" : "No\n";
    }
    fwrite(answer.data(), 1, answer.size(), stdout);
    return 0;
}
```

## Complexity

Each pass is read, checked and linked once.

| phase | time | space |
|---|---|---|
| pass reading | one pass over M passes | two edge arrays |
| reverse search | one visit per reachable site and one scan of its reverse passes | queue and mark arrays |
| final check | one pass over field sites | no extra space |

| measure | Big O |
|---|---|
| time per test | O(M + W*H) |
| space per test | O(M + W*H) |
| total time | O(sum of M + sum of W*H) |

Testing each position with its own search would cost O(M * W*H) time. The single reverse search gives the same answer in linear time.

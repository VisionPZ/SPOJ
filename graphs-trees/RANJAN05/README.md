# RANJAN05 — Road Map (SPOJ)

<https://www.spoj.com/problems/RANJAN05/>

## Problem

A village road map is a tree. It is written down as one parent per village: for every village except the capital, the parent is the neighbor one step closer to the capital. The capital moves from `a` to `b`, so the same tree needs a fresh parent list rooted at `b`.

Input holds one line with `x a b`, then `x - 1` integers. Those integers are the parents of villages `1` to `x` in increasing order, leaving out `a`. Output `x - 1` integers: the parents of villages `1` to `x` in increasing order, leaving out `b`.

| Item | Bound |
|---|---|
| Villages `x` | 2 to 50000 |
| Capitals `a`, `b` | 1 to `x`, with `a != b` |
| Judge limit | 1 s (the page prints 1 s to 1.580 s), 1536 MB, 50000 B source |

The sample input:

```
3 2 3
2 2
```

The sample output:

```
2 3
```

## Idea

Think of the single road between the two capitals as a row of signposts. After the move, each sign on that road points the other way, and every side street keeps its sign.

The algorithm is a breadth-first search from `b` over the tree stored as neighbor lists. Each village is reached once, and its new parent is the neighbor that reached it. The search does `O(1)` work per edge, `O(x)` in total.

The naive way walks from `b` to each village separately, costing `O(x)` per village and `O(x^2)` overall. At `x = 50000` that is 2.5 billion steps.

The takeaway: re-rooting a tree is one traversal, not one rebuild per village.

## Why It Works

1. The road map is a tree, so exactly one path joins any two villages.
2. A breadth-first search from `b` follows those unique paths, so the first visit to a village is final.
3. The neighbor that reaches a village sits one step closer to `b`, which is exactly the parent the new list needs.
4. The old capital never appears in the logic beyond giving the edges, and each edge is stored in both directions.
5. Printing villages in index order and skipping `b` matches the required output shape.

| Term | Meaning |
|---|---|
| `villageCount` | number of villages, `x` |
| `oldCapital`, `newCapital` | the capitals `a` and `b` |
| `oldParent` | the parent read for one village |
| `adjacency` | the tree as neighbor lists, each edge in both directions |
| `newParent` | the parent after the move |
| `queue` | the breadth-first frontier |

A script trace of the second statement example:

```
input: 6 2 4
parents: 6 1 2 4 2

old parents (village 1..6): 6 0 1 2 4 2
path from b to a: 4 -> 2
flipped parent of 2 is now 4
new parents (village 1..6): 6 4 1 0 4 2
printed order skips b: 6 4 1 4 2
```

Only village 2 changes parent, because only it lies on the road between 2 and 4.

## Code

**Input scan.** Read the whole stream once, then walk it with a digit scanner.

```cpp
    std::string inputData;
    char readBuffer[1 << 16];
    size_t readCount;
    while ((readCount = fread(readBuffer, 1, sizeof readBuffer, stdin)) > 0) {
        inputData.append(readBuffer, readCount);
    }

    size_t scanPos = 0;

    auto nextInt = [&]() {
        while (scanPos < inputData.size()
               && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
            ++scanPos;
        }
        int value = 0;
        while (scanPos < inputData.size()
               && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return value;
    };
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It touches each input byte once.

**Build the tree.** The parent list gives one edge per village, added in both directions.

```cpp
    int villageCount = nextInt();
    int oldCapital = nextInt();
    int newCapital = nextInt();

    std::vector<std::vector<int>> adjacency(villageCount + 1);
    for (int village = 1; village <= villageCount; ++village) {
        if (village == oldCapital) {
            continue;
        }
        int oldParent = nextInt();
        adjacency[village].push_back(oldParent);
        adjacency[oldParent].push_back(village);
    }
```

Storing both directions is what lets the search start anywhere, not only at `a`.

**Search from the new capital.** The queue holds at most every village, and each edge is scanned twice.

```cpp
    std::vector<int> newParent(villageCount + 1);
    std::vector<int> queue(villageCount);
    int queueHead = 0;
    int queueTail = 0;
    newParent[newCapital] = -1;
    queue[queueTail] = newCapital;
    ++queueTail;
    while (queueHead < queueTail) {
        int village = queue[queueHead];
        ++queueHead;
        for (int neighbor : adjacency[village]) {
            if (newParent[neighbor] == 0) {
                newParent[neighbor] = village;
                queue[queueTail] = neighbor;
                ++queueTail;
            }
        }
    }
```

The root starts at `-1` so it counts as visited, and every other unvisited village holds `0`. Village numbers start at 1, so `0` is a safe marker.

**Output.** One buffer, one write, with single spaces between numbers.

```cpp
    std::string outputBuffer;
    bool firstOutput = true;
    for (int village = 1; village <= villageCount; ++village) {
        if (village == newCapital) {
            continue;
        }
        if (firstOutput) {
            firstOutput = false;
        } else {
            outputBuffer.push_back(' ');
        }
        outputBuffer += std::to_string(newParent[village]);
    }
    outputBuffer.push_back('\n');
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
```

Skipping `newCapital` leaves exactly `x - 1` numbers, and the flag avoids a trailing space.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and scan | `O(input bytes)` | `O(input bytes)` |
| Build adjacency | `O(x)` | `O(x)` |
| Breadth-first search | `O(x)` | `O(x)` |
| Output | `O(x)` | `O(x)` |

| Measure | Big O |
|---|---|
| Time | `O(x)` |
| Space | `O(x)` |

The total is linear in the village count. Rebuilding the parent list by walking from `b` to each village would cost `O(x^2)`, which is why the single traversal matters.

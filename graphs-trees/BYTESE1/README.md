# BYTESE1 - Lucius Dungeon (SPOJ)

<https://www.spoj.com/problems/BYTESE1/>

## Problem

Harry starts in room (1,1) of an M by N dungeon grid and must reach Hermione's room (a,b) before a bomb with T seconds left goes off. Killing the guards in a room costs that room's guard time, and Harry pays it in every room he enters, the first and the last included. Print `NO` when the quickest route needs more than T seconds; otherwise print `YES` and the seconds to spare.

Input: the test count K, then for each case M and N, M lines of N single-digit guard times, and a final line with a, b and T.

| item | bound |
|---|---|
| test cases K | 1 to 20 |
| rows M, columns N | 1 to 100 |
| guard time per room | single digit |
| bomb time T | not bounded in the statement |
| judge limit | 1 s (page range 1 s to 1.669 s), 1536 MB |

Sample input:

```
2
4 3 
2 3 2
2 5 1
5 3 1
3 1 1
4 2 15
2 2
1 2
1 1
2 2 2
```

Sample output:

```
YES
4
NO
```

## Idea

Treat each room as a toll booth: entering it costs its guard time, and Harry wants the cheapest toll route. That is Dijkstra's algorithm on the grid, with the cost of one move equal to the guard time of the room entered. A binary min-heap always expands the room with the smallest known arrival time, so each room settles once with its true cheapest time. Checking every route instead grows exponentially with the grid.

Each room pays one heap pop and at most four relaxations, so one case costs O(M N log(M N)).

## Why It Works

1. A route's arrival time is the sum of the guard times of the rooms it enters, and every guard time is non-negative.
2. The start room is entered before the first move, so its distance starts at its own guard time.
3. With non-negative fees, the room popped with the smallest tentative time is final: no later route can arrive cheaper.
4. Relaxing the four orthogonal neighbors covers every legal move.
5. The target can end the search early, and its final time decides YES or NO.

| term | meaning |
|---|---|
| `guardTimes` | fee paid on entering each room |
| `distances` | cheapest known arrival time per room |
| `pending` | min-heap of (arrival time, room) |
| `bombTime` | deadline for reaching Hermione |

For the first sample case the route (1,1) -> (1,2) -> (1,3) -> (2,3) -> (3,3) -> (4,3) -> (4,2) pays 2+3+2+1+1+1+1 = 11, leaving 15-11 = 4 seconds. No route reaches Hermione with more to spare.

## Code

**Cheapest-first expansion.** Stale heap entries are dropped, and the target ends the search.

```cpp
      const Entry current = pending.top();
      pending.pop();
      const int arrivalTime = current.first;
      const int cellIndex = current.second;
      if (arrivalTime != distances[cellIndex]) continue;
      if (cellIndex == targetIndex) break;
```

**Relaxing a room.** Each of the four neighbors is entered at its own guard cost.

```cpp
      const int nextRows[4] = {row - 1, row + 1, row, row};
      const int nextCols[4] = {col, col, col - 1, col + 1};
      for (int direction = 0; direction < 4; direction++) {
        const int nextRow = nextRows[direction];
        const int nextCol = nextCols[direction];
        if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols) continue;
        const int nextIndex = nextRow * cols + nextCol;
        const int nextTime = arrivalTime + guardTimes[nextIndex];
        if (nextTime < distances[nextIndex]) {
          distances[nextIndex] = nextTime;
          pending.push(Entry(nextTime, nextIndex));
        }
      }
```

**Answer.** The spare time is the deadline minus the shortest arrival.

```cpp
    if (static_cast<long long>(distances[targetIndex]) <= bombTime) {
      std::printf("YES\n%lld\n", bombTime - distances[targetIndex]);
    } else {
      std::printf("NO\n");
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(M N log(M N)) | O(M N) |
| all cases | O(K M N log(M N)) | O(M N) |

| measure | Big O |
|---|---|
| time | O(K M N log(M N)) |
| space | O(M N) |

Enumerating routes is exponential, so the heap search gives the usable bound.

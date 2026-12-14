# ESJAIL - Escape from Jail (SPOJ)

<https://www.spoj.com/problems/ESJAIL/>

## Problem

A prison has N chambers joined by M two-way corridors. K chambers hold doors and K chambers hold keys; the key in chamber A opens the door in chamber B. Harry starts in chamber 1 and must reach the exit in chamber N. Entering a door chamber is only allowed while carrying its key. Several test cases follow each other and end with `-1 -1 -1`.

| item | bound |
|---|---|
| N | 4 to 100000 |
| K | 1 to N/2 |
| M | 1 to 100000 |
| key/door chambers | 2 to N-1 |

Sample:

```
4 1 4
2 3
3 4
2 3
1 3
2 4
6 2 5
5 4
3 2
2 6
2 5
1 4
1 5
3 4
4 1 1
3 2
2 3
-1 -1 -1
```

Output:

```
N
Y
N
```

## Idea

Run a BFS from chamber 1. When a corridor leads to a door chamber whose key is not held yet, the door is not discarded: it is marked pending and revisited as soon as its key is picked up. Keys are permanent, so each door is entered at most once.

## Why It Works

1. Corridors are undirected and keys are never consumed, so reachability only grows.
2. A door chamber differs from an ordinary chamber only at the moment of first entry, and that entry succeeds when the key is in hand.
3. A door reached without its key is recorded as pending instead of being dropped, so the visit is not lost.
4. When a key is found, its pending door is queued and explored like any other chamber, unlocking whatever lies behind it.
5. The BFS therefore visits exactly the chambers Harry can legally reach; the answer is `Y` exactly when chamber N is visited.

| term | meaning |
|---|---|
| `visited` | chambers already queued |
| `have` | keys collected |
| `pending` | doors seen but still locked |
| `doorChamber` | chamber holding door number i |

## Code

```cpp
        int door = doorOf[u];
        if (door >= 0 && !have[door]) {
          pending[door] = 1;
          continue;
        }
```

```cpp
      int key = keyOf[v];
      if (key >= 0 && !have[key]) {
        have[key] = 1;
        if (pending[key] && !visited[doorChamber[key]]) {
          visited[doorChamber[key]] = 1;
          bfs.push(doorChamber[key]);
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N + M + K) | O(N + M + K) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the input |

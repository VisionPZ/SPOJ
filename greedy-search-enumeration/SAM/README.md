# SAM — Toy Cars (SPOJ)

<https://www.spoj.com/problems/SAM/>

## Problem

Jasio wants a sequence of p toy cars. k cars fit on the floor. When Jasio's mother brings a car down from the shelf, that counts. When the floor is full and Jasio asks for a car not on the floor, she puts one car back on the shelf first, then brings down the one Jasio wants. Compute the minimum number of times she has to bring a car down.

**Input:** H test cases (H ≤ 16). Each case starts with three integers n, k, p (1 ≤ k ≤ n ≤ 100000, p ≤ 500000). Then p integers a_i (1 ≤ a_i ≤ n) follow.

**Output:** One integer per test case on its own line.

| Car types | `n` ≤ 10^5 |
| --- | --- |
| Floor capacity | `k` ≤ `n` |
| Sequence length | `p` ≤ 5×10^5 |
| Test cases | `H` ≤ 16 |
| Time limit | 2000 ms |

**Sample**

Input:
```
1 3 2 7 1 2 3 1 3 1 2
```

Output:
```
4
```

## Idea

Think of the floor as a display shelf that can show only k cars at once. When a new car arrives and the display is full, swap out the car whose next appearance is farthest in the future — that is Belady's optimal offline algorithm, and it gives the minimum possible fetch count. Each fetch is one trip to the shelf. The cost per request is O(log k) using a priority queue keyed by next-use distance.

## Why It Works

1. **Belady's rule** — When the floor is full, evict the car whose next use is farthest in the future (or never used again). This is provably optimal for minimizing page faults in an offline setting.

2. **Precomputed next use** — Walk the sequence backward. For each position i, record the position of the next occurrence of that car. A car with no further occurrence gets a sentinel value `p + 1` (larger than any real position).

3. **Max-heap eviction** — Maintain a max-heap of (next_use, car) pairs for cars on the floor. When a car is needed, push its precomputed next_use. If the car is already on the floor, push a new entry with the updated next_use (stale entries are skipped during eviction by checking the `onFloor` array). When evicting, pop the heap until a valid target is found.

## Code

The solution uses block IO for speed: one `fread`-style integer scanner and a buffered output writer.

```cpp
#include <cstdio>
#include <queue>
#include <vector>

const int flushBufferSize = 1 << 17;
const int maxValue = 100000;

int testCount, carCount, floorCapacity, requestCount;
int requests[500001];
int nextPosition[500001];
int positionBuffer[100001];
bool onFloor[100001];
char outputBuf[flushBufferSize];
int outputPos;
std::priority_queue<std::pair<int, int> > evictionHeap;
```
Includes and data structures. `requests` holds the sequence, `nextPosition` stores precomputed next occurrences, `positionBuffer` tracks the latest occurrence of each car during preprocessing.

```cpp
void flushOutput() {
  fwrite(outputBuf, 1, outputPos, stdout);
  outputPos = 0;
}

void writeInt(int value) {
  char tmp[12];
  int pos = 11;
  tmp[11] = 0;
  if (value == 0) tmp[--pos] = '0';
  else while (value) { tmp[--pos] = '0' + (value % 10); value /= 10; }
  int len = 11 - pos;
  if (outputPos + len >= flushBufferSize) flushOutput();
  for (int i = 0; i < len; i++) outputBuf[outputPos++] = tmp[pos + i];
}
```
Buffer-flush output: accumulates digits in a small buffer, writes in 128 KiB blocks. Avoids per-call overhead of `printf`.

```cpp
int readInt() {
  int c = getchar();
  while (c < '0' || c > '9') c = getchar();
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = getchar();
  }
  return value;
}
```
Whitespace-skipping integer reader. Reads `stdin` character by character, extracting decimal values.

```cpp
    nextPosition[requestCount + 1] = requestCount + 1;
    for (int i = requestCount; i >= 1; i--) {
      int car = requests[i];
      nextPosition[i] = positionBuffer[car];
      positionBuffer[car] = i;
    }
```
Precomputation pass: walk backward, storing the next occurrence of each car into `nextPosition[i]`. `positionBuffer[car]` holds the last-seen position and is reset to `p+1` (never again).

```cpp
    while (!evictionHeap.empty()) evictionHeap.pop();
    int onFloorCount = 0;
    int fetchCount = 0;
    for (int i = 1; i <= requestCount; i++) {
      int car = requests[i];
      if (onFloor[car]) {
        evictionHeap.push(std::make_pair(nextPosition[i], car));
        continue;
      }
      fetchCount++;
      if (onFloorCount == floorCapacity) {
        while (true) {
          int evictTarget = evictionHeap.top().second;
          evictionHeap.pop();
          if (!onFloor[evictTarget]) continue;
          onFloor[evictTarget] = false;
          break;
        }
      } else {
        onFloorCount++;
      }
      onFloor[car] = true;
      evictionHeap.push(std::make_pair(nextPosition[i], car));
    }
```
Main loop. If the car is already on the floor, push its updated next_use into the heap. Otherwise count a fetch. If the floor is at capacity, pop the heap until a valid (still on the floor) car is found, mark it evicted. Then bring the new car down and push its next_use.

## Complexity

| Phase | Time | Space |
| --- | --- | --- |
| Precomputation | O(p) | O(n) |
| Main loop | O(p log k) | O(k) heap |
| Total | O(p log k) | O(n + p) |

**Table:** p ≤ 5×10^5, so log k ≤ 17. The heap never exceeds k + p entries because each request pushes at most one entry. Naively scanning the floor on every eviction would cost O(pk) — the heap reduces this to O(p log k).
# STC01 — Fire Extinguishers (SPOJ)

https://www.spoj.com/problems/STC01/

## Problem

A palace has $N$ chambers numbered $1$ to $N$ connected by $N - 1$ corridors forming a tree, with the entrance at chamber $1$. You may place any non-negative number of fire extinguishers inside each chamber.

Each chamber must be assigned one fire extinguisher located at most $K$ corridors away, and each fire extinguisher can serve at most $S$ chambers. Print the minimum number of fire extinguishers needed.

This table lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Chambers $N$ | $1 \le N \le 100000$ |
| Capacity $S$ | $1 \le S \le N$ |
| Range $K$ | $1 \le K \le 20$ |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

When $S = 1$, every chamber needs its own extinguisher, so the largest valid answer is $100000$.

Sample input:

```text
12 3 1
1 12
3 8
7 8
8 9
2 12
10 12
9 12
4 8
5 8
8 11
6 8
```

Sample output:

```text
4
```

## Idea

Think of packing fire buckets from the dead-end hallways upward so you never buy a bucket until a room is about to fall out of reach.

Root the tree at chamber $1$ and process nodes bottom-up in reverse breadth-first order. At each node $u$, keep two small arrays indexed by distance $d \in [0, K]$ from $u$:

- `uncov[u][d]`: uncovered chambers inside $u$'s subtree at distance $d$ from $u$.
- `spare[u][d]`: unused slots from extinguishers already placed inside $u$'s subtree at distance $d$ from $u$.

Whenever `uncov[u][K]` is positive, no ancestor of $u$ can reach those chambers, so we place $\lceil \text{uncov}[u][K] / S \rceil$ extinguishers right at $u$. We then match pairs that would fall out of reach after stepping to the parent of $u$, pushing everything else upward by distance $+1$.

## Why It Works

1. Any uncovered chamber at distance $K$ from $u$ is at distance $K + 1$ from the parent of $u$, so no extinguisher placed outside $u$'s subtree can cover it. Because every extinguisher already placed in another child subtree is at distance at least $K + 1$ from that chamber, placing $\lceil \text{uncov}[u][K] / S \rceil$ extinguishers at $u$ is forced.
2. When moving from $u$ to its parent $p$, the distance of every surviving uncovered chamber and spare slot to the current root increases by $1$. Thus a pair $(i, j)$ with $i + j \in \{K, K - 1\}$ has distance sum $i + j + 2 \ge K + 1$ at $p$ and can no longer meet there.
3. Matching an expiring pair $(x, y)$ at $u$ is safe by an exchange argument: if $x$ were served outside by $y'$ at distance $d_x$ from $u$ and $y$ served outside by $x'$ at distance $d_y$ from $u$, then $i + d_x \le K$ and $j + d_y \le K$ imply $d_x + d_y \le K + 1$. Because both paths pass through $p$, $\text{dist}(x', y') \le d_x + d_y - 2 \le K - 1 \le K$, so swapping to $(x, y)$ and $(x', y')$ remains valid.
4. Matching all pairs with $i + j = K$ before pairs with $i + j = K - 1$ keeps smaller-distance entries (which reach further toward ancestors) available for future nodes.
5. At the root, no ancestors remain, so matching from the largest distance $i$ down to $0$ against the largest feasible partner $j = K - i$ down to $0$ maximizes total matches because the feasible set $[0, K - i]$ grows monotonically as $i$ shrinks.
6. Storing `spare` in `int64` prevents 32-bit overflow when many forced extinguishers each contribute up to $S$ unused slots. For example, a star of $49999$ length-$2$ paths with $S = 49999$ and $K = 1$ collects $49999 \times 49997 = 2{,}499{,}800{,}003 > 2^{31} - 1$ spare slots at the root.

This table defines every term in the bottom-up sweep.

| Term | Meaning |
| --- | --- |
| `orderArr` | Iterative BFS order starting at root `1` |
| `parentArr` | Parent node ID of each chamber in the rooted tree |
| `stride` | Width `k + 1` of each node's distance slice |
| `uncov[u*stride + d]` | Uncovered chambers in `u`'s subtree at distance `d` from `u` |
| `spare[u*stride + d]` | Unused extinguisher slots in `u`'s subtree at distance `d` from `u` |
| `need` | Forced extinguishers placed at `u` to clear distance `k` |

This table traces the sample case ($N = 12, S = 3, K = 1$) rooted at chamber $1$.

| Node | Added from children + self | Forced at node | Total | Pushed to parent (`d=1`) |
| --- | --- | --- | --- | --- |
| Leaves `2,3,4,5,6,7,10,11` | `uncov=[1,0]`, `spare=[0,0]` | `0` | `0` | `uncov[1]+=1` |
| `8` | `uncov=[1,6]`, `spare=[0,0]` | `2` | `2` | `uncov[1]+=1` |
| `9` | `uncov=[1,1]`, `spare=[0,0]` | `1` | `3` | `spare[1]+=1` |
| `12` | `uncov=[1,2]`, `spare=[0,1]` | `1` | `4` | `spare[1]+=1` |
| `1` (root) | `uncov=[1,0]`, `spare=[0,1]` | `0` | `4` | — |

The final root count matches the sample output `4`.

## Code

Fixed global arrays store the adjacency list, BFS order, distance tables, and I/O buffers without heap allocations.

```nim
const
  maxN = 100005
  maxK = 21
  maxEdges = 2 * maxN
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  head: array[maxN, int32]
  toNode: array[maxEdges, int32]
  nextEdge: array[maxEdges, int32]
  parentArr: array[maxN, int32]
  orderArr: array[maxN, int32]
  uncov: array[maxN * maxK, int32]
  spare: array[maxN * maxK, int64]
  edgeCount: int32
```

Using `int32` for `uncov` saves cache bandwidth because chamber counts never exceed $N \le 100000$, while `int64` for `spare` avoids overflow. Both I/O buffers use $2^{18}$ bytes (256 KiB).

The input scanner reads stdin in bulk chunks and parses non-negative integers directly from bytes.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Skipping bytes `<= ' '` handles extra spaces, tabs, blank lines, and CRLF line endings. Checking EOF inside the digit loop handles input without a trailing newline.

The output writer formats the final 64-bit integer into the reusable buffer and flushes before exit.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[24, char]
    var digitCount = 0
    var rem = value
    while rem > 0'i64:
      let quot = rem div 10'i64
      revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

`addEdge` stores both directions of each corridor in a flat compressed adjacency list.

```nim
proc addEdge(u: int32; v: int32) =
  toNode[edgeCount] = v
  nextEdge[edgeCount] = head[u]
  head[u] = edgeCount
  inc edgeCount
```

`main` reads the tree, builds an iterative BFS order from chamber `1`, sweeps upward to push surviving counts to each node's parent, and finishes the matching at the root.

```nim
proc main() =
  var n = 0
  if not readNextInt(n):
    return
  var s = 0
  var k = 0
  discard readNextInt(s)
  discard readNextInt(k)
  for i in 1 .. n:
    head[i] = -1'i32
  edgeCount = 0'i32
  for i in 1 ..< n:
    var u = 0
    var v = 0
    discard readNextInt(u)
    discard readNextInt(v)
    addEdge(int32(u), int32(v))
    addEdge(int32(v), int32(u))

  var qHead = 0
  var qTail = 1
  orderArr[0] = 1'i32
  parentArr[1] = 0'i32
  while qHead < qTail:
    let u = orderArr[qHead]
    inc qHead
    let p = parentArr[u]
    var e = head[u]
    while e != -1'i32:
      let v = toNode[e]
      if v != p:
        parentArr[v] = u
        orderArr[qTail] = v
        inc qTail
      e = nextEdge[e]

  let stride = k + 1
  let s64 = int64(s)
  var answer = 0'i64

  for idx in countdown(n - 1, 0):
    let u = int(orderArr[idx])
    let base = u * stride
    inc uncov[base]

    let farUncov = uncov[base + k]
    if farUncov > 0'i32:
      let need = (int64(farUncov) + s64 - 1'i64) div s64
      answer += need
      spare[base] += need * s64

    for i in 0 .. k:
      let j = k - i
      let uVal = uncov[base + i]
      if uVal > 0'i32:
        let sVal = spare[base + j]
        if sVal > 0'i64:
          var take = int64(uVal)
          if sVal < take:
            take = sVal
          uncov[base + i] = uVal - int32(take)
          spare[base + j] = sVal - take

    if idx > 0:
      for i in 0 ..< k:
        let j = k - 1 - i
        let uVal = uncov[base + i]
        if uVal > 0'i32:
          let sVal = spare[base + j]
          if sVal > 0'i64:
            var take = int64(uVal)
            if sVal < take:
              take = sVal
            uncov[base + i] = uVal - int32(take)
            spare[base + j] = sVal - take

      let pBase = int(parentArr[u]) * stride
      for d in 0 ..< k:
        uncov[pBase + d + 1] += uncov[base + d]
        spare[pBase + d + 1] += spare[base + d]
    else:
      for i in countdown(k, 0):
        var uVal = uncov[base + i]
        if uVal > 0'i32:
          for j in countdown(k - i, 0):
            let sVal = spare[base + j]
            if sVal > 0'i64:
              var take = int64(uVal)
              if sVal < take:
                take = sVal
              uVal -= int32(take)
              spare[base + j] = sVal - take
              if uVal == 0'i32:
                break
          uncov[base + i] = uVal
      var remaining = 0'i64
      for i in 0 .. k:
        remaining += int64(uncov[base + i])
      if remaining > 0'i64:
        answer += (remaining + s64 - 1'i64) div s64

  writeInt64Line(answer)
  flushOutput()

main()
```

Iterative BFS avoids recursion stack overflow on a $100000$-node path. Pushing each node's slice directly to its parent eliminates an adjacency-list loop during the DP phase.

## Complexity

This table summarizes time and space for each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan and graph build | $O(N)$ | $O(N)$ |
| Iterative BFS ordering | $O(N)$ | $O(N)$ |
| Bottom-up matching and push | $O(N K)$ | $O(N K)$ |
| Root final match | $O(K^2)$ | $O(1)$ |
| Output write | $O(1)$ | $O(1)$ buffer |
| Total | $O(N K + K^2)$ | $O(N K)$ |

At $N = 100000$ and $K = 20$, the bottom-up pass runs at most $2 \times 10^6$ array steps per loop. Total static memory is about $27$ MB, far below the $1536$ MB limit.

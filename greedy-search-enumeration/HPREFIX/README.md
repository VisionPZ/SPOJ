# HPREFIX — Yungom (SPOJ)

https://www.spoj.com/problems/HPREFIX/

## Problem

Given `n` words and an alphabet of `d` characters with non-negative costs `w_1` through `w_d`, build a prefix-free language (no word starts another word) with minimum total cost. A word costs the sum of its character costs, and the language costs the sum of all `n` word costs.

Input holds multiple test cases, each with `n` and `d` on one line and `d` costs on the next, ending at `0 0`. Print one integer per test case: the minimum total cost.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Words `n` | `1 <= n <= 200` |
| Alphabet size `d` | `1 <= d <= 200` |
| Character costs `w_i` | Non-negative integers |
| Terminator | `0 0` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The single-word case uses the empty word at cost `0`, and every multi-word case forms leaves in a rooted `d`-ary tree.

Sample input:

```text
3 4
1 10 100 1000
0 0
```

Sample output:

```text
23
```

## Idea

Sort the character costs and grow a frontier of candidate words from the empty word, like splitting the cheapest open ticket into new branches at each step. At every step, remove the cheapest frontier word, add its children using the first `min(d, n)` characters, keep only the `n` cheapest words, and record their sum.

Each test case runs in `O(n^2 + d^2)` worst-case time with constant extra memory. A brute-force search over all `d`-ary tree shapes grows exponentially with `n`.

## Why It Works

1. Any prefix-free set of `n` words maps to `n` leaves of a finite subtree of the infinite `d`-ary trie (a prefix tree where every node has `d` ordered children).
2. Contracting any internal node with one child keeps the leaf count unchanged and never increases total cost because every `w_i >= 0`.
3. In an optimal tree with minimal internal-node count `K`, we have `K <= n - 1` because each internal node adds at least one leaf.
4. No leaf can cost less than any internal node; swapping a deepest internal node with a cheaper leaf strictly lowers total cost.
5. Thus the internal nodes are always the `K` cheapest trie nodes, and the leaves are the `n` cheapest nodes in their frontier (children of internal nodes not themselves internal).
6. Characters past index `n - 1` after sorting never help because the first `n` children of any internal node already beat them in cost and count.
7. Once the frontier holds `n` words and `expandCost + w_0 >= frontier[n - 1]`, every future child costs at least `frontier[n - 1]`, so no later step lowers the top-`n` sum.

This table summarizes the key terms tracked during expansion.

| Term | Meaning |
| --- | --- |
| `letterCosts` | Character costs sorted ascending |
| `usedChars` | `min(alphaSize, wordCount)` active characters |
| `frontierBuffers` | Two flat arrays holding the sorted top-`n` frontier costs |
| `expandCost` | Cheapest word popped from the frontier |
| `sumCost` | Sum of the `n` cheapest words after merging |
| `bestCost` | Lowest `sumCost` seen across all valid steps |

Only the two arrays inside `frontierBuffers` survive between steps, avoiding any heap or dynamic allocation.

This trace shows the frontier steps for three small inputs.

```text
n=3, sorted w=[1, 10, 100]
  step 0: expand=0, new=[1, 10, 100], frontier=[1, 10, 100], sum=111  <- new best
  step 1: expand=1, new=[2, 11, 101], frontier=[2, 10, 11], sum=23  <- new best
  answer=23

n=4, sorted w=[10, 10, 10, 10]
  step 0: expand=0, new=[10, 10, 10, 10], frontier=[10, 10, 10, 10], sum=40  <- new best
  step 1: expand=10, stop (10 >= 10 - 10)
  answer=40

n=5, sorted w=[0, 10, 100]
  step 0: expand=0, new=[0, 10, 100], frontier=[0, 10, 100], sum=110
  step 1: expand=0, new=[0, 10, 100], frontier=[0, 10, 10, 100, 100], sum=220  <- new best
  step 2: expand=0, new=[0, 10, 100], frontier=[0, 10, 10, 10, 100], sum=130  <- new best
  step 3: expand=0, new=[0, 10, 100], frontier=[0, 10, 10, 10, 10], sum=40  <- new best
  answer=40
```

The second case stops early because every new child costs at least `20`, while the worst kept word already costs `10`.

## Code

Pragmas disable runtime checks, enable C optimization, and allocate fixed I/O and frontier buffers.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxLimit = 205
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
  letterCosts: array[maxLimit, int64]
  frontierBuffers: array[2, array[maxLimit, int64]]
```

The bulk reader and digit scanner consume stdin in 256 KiB chunks with zero per-token allocation.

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

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Each call checks buffer space before appending digits, avoiding per-line system calls.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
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

Shell sort orders `letterCosts` in place with zero imports and tiny code size.

```nim
proc sortCosts(count: int) =
  var gap = count div 2
  while gap > 0:
    for idx in gap ..< count:
      let key = letterCosts[idx]
      var pos = idx
      while pos >= gap and letterCosts[pos - gap] > key:
        letterCosts[pos] = letterCosts[pos - gap]
        pos -= gap
      letterCosts[pos] = key
    gap = gap div 2
```

Each iteration pops `expandCost`, checks the subtraction-safe stop guard, merges two sorted streams into the alternate buffer, and updates `bestCost`.

```nim
proc solveCase(wordCount, alphaSize: int): int64 =
  if wordCount <= 1:
    return 0'i64
  sortCosts(alphaSize)
  let usedChars = if alphaSize < wordCount: alphaSize else: wordCount
  var curSide = 0
  var frontierLen = 1
  frontierBuffers[curSide][0] = 0'i64
  var hasBest = false
  var bestCost = 0'i64
  let cheapestLetter = letterCosts[0]

  for stepIdx in 0 .. wordCount - 2:
    let expandCost = frontierBuffers[curSide][0]
    if frontierLen == wordCount and cheapestLetter >= frontierBuffers[curSide][wordCount - 1] - expandCost:
      break
    let nextSide = 1 - curSide
    var oldIdx = 1
    var charIdx = 0
    var nextLen = 0
    var sumCost = 0'i64
    while nextLen < wordCount and (oldIdx < frontierLen or charIdx < usedChars):
      var picked = 0'i64
      if oldIdx < frontierLen:
        if charIdx >= usedChars:
          picked = frontierBuffers[curSide][oldIdx]
          inc oldIdx
        else:
          let oldVal = frontierBuffers[curSide][oldIdx]
          let newVal = expandCost + letterCosts[charIdx]
          if oldVal <= newVal:
            picked = oldVal
            inc oldIdx
          else:
            picked = newVal
            inc charIdx
      else:
        picked = expandCost + letterCosts[charIdx]
        inc charIdx
      frontierBuffers[nextSide][nextLen] = picked
      sumCost += picked
      inc nextLen
    curSide = nextSide
    frontierLen = nextLen
    if frontierLen == wordCount:
      if not hasBest or sumCost < bestCost:
        bestCost = sumCost
        hasBest = true

  result = bestCost
```

Subtracting `expandCost` on the right side prevents signed 64-bit overflow when costs approach large bounds.

The driver stops at the `0 0` sentinel and flushes any remaining buffered output once before exit.

```nim
proc main() =
  var rawWords = 0'i64
  var rawAlpha = 0'i64
  while readNextInt64(rawWords) and readNextInt64(rawAlpha):
    if rawWords == 0'i64 and rawAlpha == 0'i64:
      break
    let wordCount = int(rawWords)
    let alphaSize = int(rawAlpha)
    for charIdx in 0 ..< alphaSize:
      var costVal = 0'i64
      discard readNextInt64(costVal)
      letterCosts[charIdx] = costVal
    writeIntLine(solveCase(wordCount, alphaSize))
  flushOutput()

main()
```

## Complexity

This table breaks down time and memory cost per test case across each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input case | `O(d)` | `O(1)` |
| Sort `letterCosts` | `O(d^2)` worst case | `O(1)` |
| Frontier expansion and merge | `O(n^2)` | `O(n)` |
| Total per case | `O(n^2 + d^2)` | `O(n + d)` |

With `n <= 200` and `d <= 200`, the loop performs at most 40,000 comparisons per case and uses static buffers under 10 KiB total. A full untruncated priority queue expands up to `n * d` entries in `O(n d log(n d))`, whereas keeping only the top `n` entries cuts both work and memory.

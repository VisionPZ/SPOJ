# MLK — Milk Trading (SPOJ)

<https://www.spoj.com/problems/MLK/>

## Problem

Houses stand in one row along a road. Each house sells a number of milk bottles (a positive count) or buys them (a negative count). Carrying one bottle to a neighboring house costs one unit of work. Find the least total work that serves every house exactly.

Input is the house count N, then N integers, one per house. Output is the single minimum work number.

| Item | Bound |
|---|---|
| Houses N | 2 to 1,000,000 |
| Bottles per house Bi | -1000 to 1000 |
| Supply and demand | always equal, so the counts sum to 0 |
| Judge limit | 0.203 s, 1536 MB, 50000 B source |

The million-house bound drives the design: bulk input and a 64-bit work total.

The sample:

```
5
5
-4
1
-3
1
```

```
9
```

## Idea

The minimum work equals how much milk must cross each gap between neighboring houses. Picture the road as a line of doorways. After every house, note the running balance of milk; every bottle that crosses a doorway costs one unit of work. The total is the sum of the absolute balances.

The algorithm is a prefix-sum sweep. Keep `milkBalance` (the running sum of the counts seen) and add its absolute value to `totalWork` after each house. Each of the N houses costs one addition, so the pass is linear. The naive way moves bottles one at a time between houses, which is O(N times the bottles moved) and can reach billions of steps.

The takeaway: the cheapest plan costs the same as the net flow across every gap, and the net flow is a prefix sum.

## Why It Works

1. Cut the road after house i. The houses on the left sell minus buy exactly the prefix sum `milkBalance` bottles.
2. Every transport plan must move that net amount across the cut, so it pays at least `|milkBalance|` there.
3. Moving the surplus across each cut in the needed direction achieves exactly `|milkBalance|` per cut, so the lower bound is reachable.
4. The last prefix is zero because supply equals demand, so no bottles are left over.

The main terms:

| Term | Meaning |
|---|---|
| `milkBalance` | running prefix sum of bottle counts |
| `totalWork` | sum of the absolute balances so far |
| `houseCount` | N, read from the input |

The table names the quantities in the sweep.

A script trace of the sample:

```
house  bottles  balance  |balance|  work
1      5        5        5          5
2      -4       1        1          6
3      1        2        2          8
4      -3       -1       1          9
5      1        0        0          9
answer 9
```

The final work value 9 matches the sample output.

## Code

**Bulk input.** The whole stream is read once into one buffer through fixed-size blocks.

```nim
var inputData = ""
var readBlock = newString(readBlockBytes)

while true:
  let readBytes = stdin.readBuffer(addr readBlock[0], readBlockBytes)
  if readBytes <= 0:
    break
  let previousLength = inputData.len
  inputData.setLen(previousLength + readBytes)
  copyMem(addr inputData[previousLength], addr readBlock[0], readBytes)
```

`readBuffer` returns 0 at end of input, so the loop ends on the first empty read. Each block costs one copy, so the read is linear in the input size.

**Integer scanner.** A hand scanner walks the buffer and handles a leading minus sign.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  sign * value
```

Skipping to the next digit or minus means spaces, tabs, CRLF and blank lines all parse. The scanner never allocates, so it costs one step per input byte.

**Prefix sweep.** Add each house count, then add the absolute balance to the work.

```nim
let houseCount = nextInt()
var milkBalance = 0'i64
var totalWork = 0'i64

for _ in 0..<houseCount:
  milkBalance += nextInt()
  if milkBalance < 0:
    totalWork -= milkBalance
  else:
    totalWork += milkBalance
```

Both totals are 64-bit. A prefix can reach 10^9 and the sum can reach 2.5 * 10^14, which overflows a 32-bit integer.

**Output.** One number and one newline.

```nim
stdout.write $totalWork & "\n"
```

The answer is a single integer, so one write is enough.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Scan and sweep | `O(N)` | `O(1)` |
| Output | `O(1)` | `O(1)` |

The table shows the sweep is a single linear pass.

| Measure | Big O |
|---|---|
| Time | `O(input bytes)` |
| Space | `O(input bytes)` for the input buffer, `O(1)` for the sweep |

Simulating each bottle move instead is `O(N * 1000)` per house in the worst case, about a billion steps at the maximum input.

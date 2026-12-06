# AMR12I — Saruman of Many Colors (SPOJ)

<https://www.spoj.com/problems/AMR12I/>

## Problem

The input gives the wanted color of `N` soldiers in a row. One pass paints exactly `K` neighboring soldiers with a single chosen color, and a later pass may overwrite an earlier one. Find the fewest passes that leave every soldier in its wanted color, or report impossibility.

Input starts with `T`, the test count. Each case gives `N` and `K`, then a string of `N` lowercase color letters. Print one integer per case: the minimum stroke count, or `-1` when the target cannot be produced.

| item | bound |
|---|---|
| test cases `T` | 1 to 50 |
| soldiers `N` | 1 to 20000 |
| stroke width `K` | 1 to `N` |
| colors | lowercase `a` to `z` |
| judge limit | 2000 ms, 1536 MB |

A stroke must fit inside the row, so its start index cannot exceed `N - K`.

Sample input:

```
2
3 2
rgg
3 3
rgg
```

Sample output:

```
2
-1
```

## Idea

Work backward from the last stroke, like peeling a painted fence one layer at a time. That last stroke must paint exactly `K` soldiers that all want the same color. Remove it and its `K` soldiers stop mattering. Repeat.

A maximal run of `L` equal colors needs `ceil(L / K)` removals, because one stroke settles at most `K` soldiers of that run. If every run is shorter than `K`, no stroke can be removed first, so the answer is `-1`. Otherwise the answer is the sum of `ceil(L / K)` over all runs.

The scan charges each soldier once, so it costs O(N) per case and O(1) extra memory. The start-by-start DP costs O(N × K) per case.

## Why It Works

1. Take the last stroke of any valid sequence. Nothing repaints its `K` soldiers afterward, so all `K` must want one color.
2. Removing that stroke frees its `K` soldiers. An earlier stroke may paint them any color.
3. Repeat the removal. A stroke can go when every soldier it still controls in its `K`-window wants the same color.
4. A run of `L` equal soldiers needs at least `ceil(L / K)` removals. Each removal clears at most `K` soldiers of that run.
5. A stroke that spans two runs of one color must cross a run of another color. Those crossing soldiers must be removed first, so the spanning stroke saves nothing.
6. If the longest run is shorter than `K`, no stroke can be the last one, so the answer is `-1`.
7. A matching sequence exists. Pick a run of at least `K` and paint a `K`-block there last. Cut every run into `K`-chunks and sweep from both ends toward that block. Each chunk is one stroke, so the total is the sum of the ceilings.

| term | meaning |
|---|---|
| `L` | length of one maximal run of equal colors |
| `K` | soldiers painted by one stroke |
| `ceil(L / K)` | strokes charged to that run |
| longest run `< K` | no first removal, answer `-1` |
| total | sum of `ceil(L / K)` over all runs |

The table reduces the target string to its run lengths.

A script trace of four targets follows, with the runs and their charges.

| case | runs | strokes per run | total | verdict |
|---|---|---|---|---|
| `rgggr`, K = 3 | r:1, g:3, r:1 | ceil(1/3) = 1, ceil(3/3) = 1, ceil(1/3) = 1 | 3 | `3` |
| `aaab`, K = 2 | a:3, b:1 | ceil(3/2) = 2, ceil(1/2) = 1 | 3 | `3` |
| `abab`, K = 2 | a:1, b:1, a:1, b:1 | ceil(1/2) = 1, ceil(1/2) = 1, ceil(1/2) = 1, ceil(1/2) = 1 | - | `-1` |
| `aaabbbbaaa`, K = 4 | a:3, b:4, a:3 | ceil(3/4) = 1, ceil(4/4) = 1, ceil(3/4) = 1 | 3 | `3` |

When the longest run is below `K` the total is impossible, as the `abab` row shows.

## Code

**Input and input helpers.** All input is read once, then each case header and color string are taken from it.

```nim
const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or data[pos] == '\r' or data[pos] == '\t'):
    pos += 1
  var word = ""
  while pos < data.len and data[pos] != ' ' and data[pos] != '\n' and data[pos] != '\r' and data[pos] != '\t':
    word.add data[pos]
    pos += 1
  return word
```

`nextInt` skips whitespace, then reads the digits.
`nextWord` returns the color string.
Both walk one shared input buffer.

**Run scan and buffered output.** Each maximal run is charged `ceil(L / K)` strokes.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let soldierCount = nextInt(inputData, scanPos)
  let strokeWidth = nextInt(inputData, scanPos)
  let colorText = nextWord(inputData, scanPos)
  var strokeCount = 0
  var longestRun = 0
  var runStart = 0
  while runStart < soldierCount:
    var runEnd = runStart + 1
    while runEnd < soldierCount and colorText[runEnd] == colorText[runStart]:
      runEnd += 1
    let runLength = runEnd - runStart
    if runLength > longestRun:
      longestRun = runLength
    strokeCount += (runLength + strokeWidth - 1) div strokeWidth
    runStart = runEnd
  if longestRun < strokeWidth:
    appendOutput("-1\n")
  else:
    appendOutput($strokeCount)
    outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

`runEnd` finds the end of the current run.
`longestRun < strokeWidth` reports the impossible case.
`appendOutput` flushes once per 128 KiB block.

## Complexity

Each soldier enters exactly one run, so the scan is linear.

| phase | time | space |
|---|---|---|
| input read | O(total input bytes) | one input string |
| run scan | O(N) per case | O(1) extra |
| output | one line per case | block buffer |

| measure | Big O |
|---|---|
| time per case | O(N) |
| time for all cases | O(sum of N) |
| extra space | O(1) |

Scanning every legal start at every soldier costs O(N × K) per case. The run scan touches each soldier once.

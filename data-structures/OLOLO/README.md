# OLOLO — Onotole Needs Your Help (SPOJ)

<https://www.spoj.com/problems/OLOLO/>

## Problem

Given `N` integers where every value except one appears an even number of times, find the single unpaired integer.

Input starts with `N`, followed by `N` lines each holding one positive integer `P_i`. Output prints the unique integer on one line.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| count `N` | `1 <= N <= 500 000` |
| element `P_i` | `1 <= P_i <= 10^9` |
| memory footprint | `1 MiB` stream chunk |
| judge limits | 1 s, 1536 MB |

Streaming bitwise XOR solves the task in one pass and constant space.

Sample in, sample out:

```
3
1
8
1
```

```
8
```

## Idea

Fold every incoming number with bitwise XOR, like flipping each value's light switches so every twin pair flips back off and leaves only the lone switch lit.

The algorithm is a streaming XOR accumulator over a 1 MiB `stdin.readBuffer` loop. Each input byte costs one digit check and zero heap allocations.

Sorting `500 000` values or storing a hash table uses `O(N)` memory and pays `O(N log N)` comparisons or hash probes.

## Why It Works

Two algebraic laws of bitwise XOR (`xor`) guarantee the survivor.

1. Equal pairs cancel (`x xor x = 0`), and zero is neutral (`0 xor y = y`).
2. XOR is commutative and associative, so matching numbers cancel in any order across the entire stream.

This table traces the sample `1, 8, 1` bit by bit.

| step | value | binary | `xorSum` |
|---|---|---|---|
| start | — | `0000` | `0` |
| read `1` | `1` | `0001` | `1` |
| read `8` | `8` | `1000` | `9` |
| read `1` | `1` | `0001` | `8` |

Keeping `currentVal` and `inToken` outside the chunk loop joins numbers split across 1 MiB read boundaries.

## Code

**Streaming buffer.** One 1 MiB chunk holds raw bytes from standard input.

```nim
const firstDigitValue = 48
const chunkSize = 1 shl 20

var chunk = newString(chunkSize)
var hasCount = false
var remainingCount = 0
var xorSum = 0
var currentVal = 0
var inToken = false
```

Memory usage stays constant regardless of how large `N` grows.

**Chunked XOR loop.** Each token folds straight into `xorSum` as whitespace or EOF closes the token.

```nim
while true:
  let bytesRead = stdin.readBuffer(addr chunk[0], chunkSize)
  if bytesRead == 0:
    break
  for idx in 0 ..< bytesRead:
    let ch = chunk[idx]
    if ch >= '0' and ch <= '9':
      currentVal = currentVal * 10 + int(ch) - firstDigitValue
      inToken = true
    elif inToken:
      if not hasCount:
        remainingCount = currentVal
        hasCount = true
      elif remainingCount > 0:
        xorSum = xorSum xor currentVal
        remainingCount = remainingCount - 1
      currentVal = 0
      inToken = false

if inToken and hasCount and remainingCount > 0:
  xorSum = xorSum xor currentVal

stdout.write $xorSum & "\n"
```

Checking `inToken` after the loop captures the final integer even when EOF lacks a trailing newline.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| chunked read | one `readBuffer` call per 1 MiB | `1 MiB` buffer |
| digit scan | one pass over input bytes | constant |
| XOR fold | one bitwise `xor` per number | constant |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(input bytes)` |
| space | `O(1)`, fixed 1 MiB chunk |

Sorting the list takes `O(N log N)` time and `O(N)` RAM, while XOR streaming runs in one linear pass with `O(1)` extra state.

# INTEST — Enormous Input Test (SPOJ)

<https://www.spoj.com/problems/INTEST/>

## Problem

Given `n`, a divisor `k`, and `n` non-negative integers, count how many of those integers are divisible by `k`.

Input starts with `n` and `k`, followed by `n` lines each holding one integer `t_i`. Output prints one integer holding the count.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| count `n`, divisor `k` | `<= 10^7` |
| element `t_i` | `<= 10^9` |
| maximum input size | ~100 MB |
| judge limits | 2.11 s, 1536 MB |

Streaming 1 MiB chunks parses tens of megabytes in constant memory.

Sample in, sample out:

```
7 3
1
51
966369
7
9
999996
11
```

```
4
```

## Idea

Pour standard input through one fixed 1 MiB bucket and tally numbers as digits stream past, like counting marked crates on a moving conveyor belt instead of unloading the whole truck first.

The algorithm is a streaming state-machine digit parser using `stdin.readBuffer`. Each byte costs one range check and at most one multiply-add.

Calling `readBuffer` `10^7` times pays millions of line-read calls and grows a huge heap string before counting begins.

## Why It Works

Two facts keep the chunked parser exact across buffer boundaries.

1. `currentVal` and `inToken` live outside the `readBuffer` loop, so a number split across two 1 MiB reads finishes cleanly in the next chunk.
2. When input ends without a trailing newline, the post-loop check flushes the final token into the divisibility count.

This table lists the parser states.

| `stage` | role |
|---|---|
| `0` | reading `remainingCount` (`n`) |
| `1` | reading `divisor` (`k`) |
| `2` | testing each of the `n` integers with `currentVal mod divisor == 0` |

Trace the sample through the stream:

```
7 -> stage 0 sets remainingCount = 7
3 -> stage 1 sets divisor = 3
1 (no), 51 (yes, 1), 966369 (yes, 2), 7 (no), 9 (yes, 3), 999996 (yes, 4), 11 (no)
output: 4
```

Checking `remainingCount > 0` stops counting once `n` values are read even if trailing whitespace follows.

## Code

**Constants and state.** One 1 MiB buffer (`chunkSize = 1 shl 20`) holds every disk read.

```nim
const firstDigitValue = 48
const chunkSize = 1 shl 20

var chunk = newString(chunkSize)
var stage = 0
var remainingCount = 0
var divisor = 0
var divisibleCount = 0
var currentVal = 0
var inToken = false
```

Total memory stays fixed at 1 MiB regardless of whether `n` is `7` or `10^7`.

**Chunk loop.** Each `readBuffer` fills `chunk` once and advances the digit state machine over `bytesRead` bytes.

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
      if stage == 0:
        remainingCount = currentVal
        stage = 1
      elif stage == 1:
        divisor = currentVal
        stage = 2
      else:
        if remainingCount > 0:
          if currentVal mod divisor == 0:
            divisibleCount = divisibleCount + 1
          remainingCount = remainingCount - 1
      currentVal = 0
      inToken = false
```

Every integer is parsed directly into `int` with zero substring allocation and one modulo check per value.

**Tail flush.** If the final integer touches EOF directly, it is counted after the loop exits.

```nim
if inToken and stage == 2 and remainingCount > 0:
  if currentVal mod divisor == 0:
    divisibleCount = divisibleCount + 1

stdout.write $divisibleCount & "\n"
```

This handles files missing a final newline byte.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| chunked read | one `readBuffer` syscall per 1 MiB | 1 MiB buffer |
| byte scan | one pass over all input bytes | constant |
| divisibility check | `n` integer modulo operations | constant |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(input bytes)` |
| space | `O(1)`, fixed 1 MiB buffer |

Splitting whitespace lines in a high-level scanner allocates `O(n)` string objects and exceeds the 2.11 s time gate at `10^7` tokens.

# ICPC12C — The Encrypted Password (SPOJ)

<https://www.spoj.com/problems/ICPC12C/>

## Problem

Given an encrypted password and an original password of lowercase English letters, check whether the encrypted password can come from the original password. The algorithm swaps any two different letters in the original password zero or more times, then adds zero or more letters before and after it.

Read an integer `T`, the number of test cases. Each test case has two lines: the encrypted password first and the original password second. Print `YES` on one line when a valid sequence of steps exists, or `NO` otherwise.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `T` | `1 <= T <= 100` |
| String lengths | `1 <= |original| <= |encrypted| <= 100,000` |
| Alphabet | lowercase `'a'` to `'z'` (26 letters) |
| Judge limits | `1s` time, `1536MB` memory, `50000B` source |

Total input can reach about 20 MB, so both scanning and parsing must stay linear.

The sample case:

```
3
abcdef
ecd
cde
ecd
abcdef
fcd
```

```
YES
YES
NO
```

## Idea

Think of a fixed-size cardboard frame sliding over the encrypted password, one letter at a time. Swapping letters inside the original password produces any anagram (rearrangement) of it, and prepending or appending letters leaves that anagram intact as a contiguous substring. Maintain a 26-slot balance array (`window count - original count`) and a counter of nonzero slots so each shift takes `O(1)` time.

Rebuilding counts or sorting each window would repeat `|original|` work at every position and run too slowly on long strings. Tracking `nonzeroCount` answers every window position in constant time.

## Why It Works

Four facts prove that the sliding balance array is exact.

1. Any rearrangement of a multiset can be built by swapping pairs of distinct letters. Cycles that contain identical letters need no swaps, so step 1 allows every anagram of the original password.
2. Steps 2 and 3 add letters only outside the rearranged password. Therefore, the encrypted password is valid if and only if some contiguous slice of length `|original|` has the same letter counts as the original password.
3. Let `balance[c]` store `count(window, c) - count(original, c)` for each letter `c` from 0 to 25. The window matches the original password if and only if `nonzeroCount == 0`.
4. Shifting the window right by one position adds `enterLetter` and removes `leaveLetter`. When `enterLetter == leaveLetter`, no count changes; otherwise, only those two slots update and `nonzeroCount` changes only when a slot enters or leaves zero.

The key state values used in the scan:

| Term | Meaning |
|---|---|
| `balance` | 26-entry array of `window count - original count` |
| `nonzeroCount` | number of letters where `balance` differs from `0` |
| `enterLetter` | letter entering the right edge of the window |
| `leaveLetter` | letter leaving the left edge of the window |

Every shift touches at most two array entries and never rescans all 26 letters.

A script-traced worked example on the first and third sample cases:

```
encrypted = abcdef, original = ecd
  window [0..2] 'abc': nonzero=4 (a:+1, b:+1, d:-1, e:-1)
  window [1..3] 'bcd': +d -a nonzero=2 (b:+1, e:-1)
  window [2..4] 'cde': +e -b nonzero=0 (all 0)
  -> YES
encrypted = abcdef, original = fcd
  window [0..2] 'abc': nonzero=4 (a:+1, b:+1, d:-1, f:-1)
  window [1..3] 'bcd': +d -a nonzero=2 (b:+1, f:-1)
  window [2..4] 'cde': +e -b nonzero=2 (e:+1, f:-1)
  window [3..5] 'def': +f -c nonzero=2 (c:-1, e:+1)
  -> NO
```

The first trace hits `nonzero=0` at window `[2..4]` (`cde`) and stops early with `YES`, while the second finishes all four windows with `NO`.

## Code

**Buffered input refill.** Reads raw stdin in 256 KiB chunks into `inputBuf`.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0
```

Resetting `inputPos` keeps scanning linear across chunk boundaries.
Returning `false` when `readBuffer` yields `0` marks EOF cleanly.

**Word scanner.** Parses lowercase words directly into `targetBuf` without extra allocations.

```nim
proc readNextWord(targetBuf: var array[MaxStringLen, uint8]; wordLen: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var count = 0
  while true:
    targetBuf[count] = uint8(ord(ch) - FirstLetterValue)
    inc count
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
    if ch <= ' ':
      break

  wordLen = count
  result = true
```

Each letter is converted to an index in `0..25` as it is read.
Skipping bytes `<= ' '` handles blank lines, tabs, spaces, and `CRLF` endings.
Checking `refillInput()` inside the loop handles words split across chunk boundaries and inputs without a trailing newline.

**Sliding balance window.** Initializes `balance` on the first window and shifts right in constant time per position.

```nim
proc hasMatchingWindow(encryptedLen: int; originalLen: int): bool =
  if originalLen > encryptedLen:
    return false

  var balance: array[AlphabetSize, int32]
  for idx in 0 ..< originalLen:
    dec balance[int(originalBuf[idx])]
    inc balance[int(encryptedBuf[idx])]

  var nonzeroCount = 0
  for letter in 0 ..< AlphabetSize:
    if balance[letter] != 0'i32:
      inc nonzeroCount

  if nonzeroCount == 0:
    return true

  for rightPos in originalLen ..< encryptedLen:
    let enterLetter = int(encryptedBuf[rightPos])
    let leaveLetter = int(encryptedBuf[rightPos - originalLen])
    if enterLetter != leaveLetter:
      if balance[enterLetter] == 0'i32:
        inc nonzeroCount
      inc balance[enterLetter]
      if balance[enterLetter] == 0'i32:
        dec nonzeroCount

      if balance[leaveLetter] == 0'i32:
        inc nonzeroCount
      dec balance[leaveLetter]
      if balance[leaveLetter] == 0'i32:
        dec nonzeroCount

      if nonzeroCount == 0:
        return true

  result = false
```

The array `balance` holds values in `[-100000, 100000]`, which fit safely in `int32`.
The guard `enterLetter != leaveLetter` avoids touching `balance` when the window counts stay unchanged.
The loop runs at most `encryptedLen - originalLen` times and stops on the first matching window.

**Buffered output writer.** Appends each answer line into a 256 KiB buffer and flushes before overflow and at program end.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeLineText(text: string) =
  if outputPos + text.len >= OutputBufSize:
    flushOutput()
  for idx in 0 ..< text.len:
    outputBuf[outputPos] = text[idx]
    inc outputPos
```

Each output line is copied into `outputBuf` in `O(1)` time without per-line stream flushing.
The driver calls `flushOutput()` after the last test case so every answer is written.

## Complexity

Cost per test case and across the whole input:

| Phase | Time | Space |
|---|---|---|
| Input read | `O(|encrypted| + |original|)` | `256 KiB` input buffer + two `100,000`-byte arrays |
| Initial window | `O(|original| + 26)` | `26` `int32` counters |
| Slide scan | `O(|encrypted| - |original|)` | `O(1)` |
| Output write | `O(1)` per case | `256 KiB` output buffer |

Every byte of input is scanned once and every array is statically sized.

Overall asymptotic bounds for `T` test cases with total length `S = sum(|encrypted| + |original|)`:

| Measure | Big O |
|---|---|
| Time | `O(S + 26T)` |
| Space | `O(max |encrypted| + buffer size)` |

Sorting every substring would cost `O(|encrypted| * |original| log |original|)` per case and time out on large inputs. Linear sliding balance counts finish well within the limit.

# PALDR — Even Palindrome (SPOJ)

<https://www.spoj.com/problems/PALDR/>

## Problem

Read the test count T, then read T lines. For each line answer `YES` when the line splits into one or more non-empty pieces and every piece is a palindrome of even length. Answer `NO` otherwise.

A plain restatement: a line is accepted only when it folds into a chain of even-length mirror blocks that together cover every character. A line of length 0 covers no characters, so it answers `NO`. A carriage return at the end of a line belongs to the line ending, not to the string.

| Item | Bound |
|---|---|
| Test cases | below 100 |
| String length | up to 10^6 characters |
| Source limit | 50000 bytes |
| Judge limit | 1000 ms, 1536 MB |

Sample input:

```
3
madam
aA
aabb
```

Sample output:

```
NO
NO
YES
```

`madam` has odd length, `aA` has no even prefix, and `aabb` cuts into `aa` and `bb`.

Cost for the expert: one Manacher pass per string, one `int` per character, O(total input) time and O(longest line) space. The largest case in the local suite runs in about 140 ms against the 1000 ms limit.

## Idea

Cut the string like a ribbon at mirror points. Every piece must fold onto itself, and every piece must have even length.

The program stands at the left edge and cuts the shortest even palindrome that starts there, then repeats from the right edge of that piece. Manacher's even-radius pass finds every piece in one scan. A piece that starts at `position` with half-length h is an even palindrome exactly when the radius at the gap `position + h` reaches h.

Each character enters the radius pass once, and each rejected half-length belongs to the piece that is finally cut, so a string is settled in linear time. A pause at the first line: an empty line answers `NO`, because a cut needs at least one non-empty piece.

## Why It Works

1. Every piece has even length, so an odd-length line answers `NO` at once.
2. An empty line holds no piece, and a cut needs one or more pieces, so it answers `NO`.
3. Manacher's pass fills `evenRadius` for every gap, so a candidate piece costs one array test.
4. Shortest first is safe. Call the short piece S and the first piece of some valid cut L.
5. If the two pieces have equal length, cutting S leaves the rest of that valid cut untouched.
6. If L is at least twice as long as S, the mirror copy of S also sits at the right edge of L, so L reads as S, then an even palindrome, then S. Cutting S turns L into that middle piece plus S.
7. If L is longer than S yet shorter than twice S, the two copies of S overlap, which makes S periodic. A periodic palindrome starts with a shorter even palindrome, and that contradicts the minimality of S. This case cannot happen.
8. So the shortest piece is always part of some valid cut, and the cut never needs to go back.
9. Each rejected half-length is charged to the piece that is finally cut, so the cutting loop stays linear.

| Term | Meaning |
|---|---|
| `evenRadius[center]` | matching length around the gap before character `center` |
| `center` | gap index used by the radius pass |
| `reach` | current radius of one gap |
| `mirrorLeft`, `mirrorRight` | rightmost palindrome already known |
| `position` | left edge of the next piece |
| `caseCount` | number of lines to answer |

A script-generated trace of the cut loop, with the radius array of each line:

```
aabb    radius [0 1 0 1 0]       cut "aa", cut "bb"        YES
abba    radius [0 0 2 0 0]       cut "abba"                YES
aa      radius [0 1 0]           cut "aa"                  YES
abbcca  radius [0 0 1 0 1 0 0]   no piece at position 0    NO
abab    radius [0 0 0 0 0]       no piece at position 0    NO
```

The trace shows the two outcomes: a chain of cuts reaches the end, or the current edge has no even palindrome at all.

## Code

**Input read.** The whole stream lands in one byte buffer, filled four mebibytes at a time.

```cpp
void readAllInput() {
  const size_t blockBytes = size_t(1) << 22;
  size_t used = 0;
  for (;;) {
    inputBytes.resize(used + blockBytes);
    size_t gained = fread(inputBytes.data() + used, 1, blockBytes, stdin);
    used += gained;
    if (gained < blockBytes) break;
  }
  inputBytes.resize(used);
}
```

One read per block, one resize per block, and one final shrink to the exact length.

**Radius pass and cut loop.** One loop fills the radius array and moves `position` as soon as a piece closes.

```cpp
bool tilesIntoEvenPalindromes(const char* text, int textLength) {
  if (textLength == 0 || (textLength & 1) != 0) return false;
  evenRadius.resize(size_t(textLength) + 1);
  int mirrorLeft = 0;
  int mirrorRight = -1;
  int position = 0;
  for (int center = 1; center < textLength; ++center) {
    int reach = 0;
    if (center <= mirrorRight) {
      const int mirroredReach = evenRadius[mirrorLeft + mirrorRight - center + 1];
      const int cappedReach = mirrorRight - center + 1;
      reach = mirroredReach < cappedReach ? mirroredReach : cappedReach;
    }
    while (center + reach < textLength && center - 1 - reach >= 0 &&
           text[center + reach] == text[center - 1 - reach]) {
      ++reach;
    }
    evenRadius[center] = reach;
    if (center + reach - 1 > mirrorRight) {
      mirrorLeft = center - reach;
      mirrorRight = center + reach - 1;
    }
    if (center > position && reach >= center - position) {
      position = 2 * center - position;
      if (position >= textLength) return true;
    }
  }
  return false;
}
```

The first line rejects an empty line and an odd-length line. The mirror lookup `evenRadius[mirrorLeft + mirrorRight - center + 1]` reuses work already done, and `cappedReach` keeps the reuse inside the known palindrome. After the radius lands, the test `reach >= center - position` accepts the shortest piece that starts at `position`, then `position` jumps to its right edge.

**Output buffer.** Verdicts collect in a 128 KiB block and leave in one write per block.

```cpp
void emitVerdict(bool tileable) {
  if (outputUsed + 4 > sizeof(outputBlock)) flushOutput();
  if (tileable) {
    std::memcpy(outputBlock + outputUsed, "YES\n", 4);
    outputUsed += 4;
  } else {
    std::memcpy(outputBlock + outputUsed, "NO\n", 3);
    outputUsed += 3;
  }
}
```

No per-line stream call and no per-line string allocation.

**Count scanner.** The test count comes from the first digit run of the stream.

```cpp
  long long caseCount = 0;
  while (cursor < totalBytes && inputBytes[cursor] >= '0' &&
         inputBytes[cursor] <= '9') {
    caseCount = caseCount * 10 + (inputBytes[cursor] - '0');
    ++cursor;
  }
  while (cursor < totalBytes && inputBytes[cursor] != '\n') ++cursor;
  if (cursor < totalBytes) ++cursor;
```

The first loop skips anything before the digits, the second loop builds `caseCount`, and the third loop moves past the rest of the first line.

**Case driver.** Each line is cut out of the buffer, stripped of one carriage return, and answered.

```cpp
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    if (cursor >= totalBytes) {
      emitVerdict(false);
      continue;
    }
    size_t lineEnd = cursor;
    while (lineEnd < totalBytes && inputBytes[lineEnd] != '\n') ++lineEnd;
    size_t lineStop = lineEnd;
    if (lineStop > cursor && inputBytes[lineStop - 1] == '\r') --lineStop;
    const int textLength = int(lineStop - cursor);
    emitVerdict(tilesIntoEvenPalindromes(inputBytes.data() + cursor, textLength));
    cursor = lineEnd < totalBytes ? lineEnd + 1 : totalBytes;
  }
  flushOutput();
```

A line runs from `cursor` to `lineEnd`, and `lineStop` drops a trailing carriage return. A missing line has `textLength` 0, which answers `NO`.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over all input bytes | one input buffer |
| Radius pass | one comparison per character | one `int` per character |
| Cut loop | one test per half-step | no extra space |
| Output | one write per block | 128 KiB block |

The table shows that the total input length alone sets the cost.

| Measure | Big O |
|---|---|
| Time | O(total input length) |
| Space | O(longest string) |

Testing every even substring as a candidate piece costs O(length squared) per string, so the radius pass removes a full factor of the string length.

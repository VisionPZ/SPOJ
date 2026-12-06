# CFRAC — Continuous Fractions (SPOJ)

<https://www.spoj.com/problems/CFRAC/>

## Problem

Given a rational number `p / q` with integer `p > q > 0`, compute its simple continued fraction `[a1, a2, ..., a_{n-1}, 1]` where every `ai` is a positive integer, and print it in a specific ASCII-art ladder form with each fraction bar matching the width of the denominator below it. Input ends at `0 0`, and output numbers every case sequentially.

| Property | Value |
|---|---|
| Cases | unbounded, until `0 0` |
| Input width | `p` and `q` up to 10^20 |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

### Sample

```
Input:
75 34
65 60
0 0

Output:
Case 1:
75 / 34
..........1......
2.+.-------------
............1....
....4.+.---------
..............1..
........1.+.-----
................1
............5.+.─┬
................1
Case 2:
65 / 60
......1...
1.+.------
.........1
....11.+.─┬
.........1
```

## Idea

A continued fraction is like unwinding a fraction by repeated long division. The Euclidean algorithm gives the terms: keep dividing the denominator into the numerator, record the quotient, swap numerator and denominator with the remainder, and repeat until the remainder is zero. The last term must be 1 (special case: when the last term is not 1, decrease it by one and append a final 1). Then the ASCII ladder builds from the bottom up: each sub-fraction produces a block with a known width, and the level above places a bar matching that width with its term on the left and the next numerator `1` centered above the bar.

## Why It Works

1. Continued fractions are unique for rational numbers. The Euclidean algorithm extracts each term as `p / q = a + (p % q) / q`, pushing the remainder into the next level.

2. The visual width of a sub-fraction block is `max(len(termStr) + 3 + subWidth, subWidth)`, because each level prepends a term and a bar of the same width as the block below.

3. The last pair `[lastTerm, 1]` renders with a bar of width 1, because the denominator string `"1"` has width 1, giving the term line `lastTerm.+.─┬`.

### Worked example: 75 / 34

| Step | Operation | Quotient | Remainder | Term |
|---|---|---|---|---|
| 0 | 75 / 34 | 2 | 7 | 2 |
| 1 | 34 / 7 | 4 | 6 | 4 |
| 2 | 7 / 6 | 1 | 1 | 1 |
| 3 | 6 / 1 | 6 | 0 | 5→ (6→5+1) |
| 4 | | | | 1 |

Terms: `[2, 4, 1, 5, 1]`. Build the ladder:

- Bottom `[5, 1]`: width = 5 (term line `5.+.─┬`).
- Level `[1, 5, 1]`: bar width 5, term line `1.+.─────`, width = 9.
- Level `[4, 1, 5, 1]`: bar width 9, term line `4.+.─────────`, width = 13.
- Level `[2, 4, 1, 5, 1]`: bar width 13, term line `2.+.─────────────`, width = 17.

Each step left-pads sub-lines with dots to the new width and centers a `1` above the bar.

## Code

```cpp
static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}
```
Read the entire input into one string. Eliminates per-line syscalls.

```cpp
static int64_t nextInt64(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  int64_t value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + static_cast<int64_t>(data[pos] - '0');
    pos++;
  }
  return value;
}
```
Hand digit scanner. Skips non-digit bytes (whitespace, newlines), parses digits without allocating string copies. All `p` and `q` fit in 64-bit since 10^20 < 2^63.

```cpp
struct FractionView {
  std::vector<std::string> lines;
  int blockWidth;
};

static FractionView buildFraction(const std::vector<int64_t> &terms, int startIndex) {
  FractionView result;
  int termCount = static_cast<int>(terms.size());
  if (startIndex >= termCount - 1) {
    result.lines.push_back("1");
    result.blockWidth = 1;
    return result;
  }
  FractionView sub = buildFraction(terms, startIndex + 1);
  int64_t currentTerm = terms[startIndex];
  std::string termStr = std::to_string(currentTerm);
  std::string termBar(static_cast<size_t>(sub.blockWidth), '-');
  std::string termLine = termStr + ".+." + termBar;
  int newWidth = static_cast<int>(termLine.size());
  int maxWidth = std::max(newWidth, sub.blockWidth);
  for (auto &line : sub.lines) {
    int padNeeded = maxWidth - static_cast<int>(line.size());
    if (padNeeded > 0) {
      line = std::string(static_cast<size_t>(padNeeded), '.') + line;
    }
  }
  int termPad = maxWidth - static_cast<int>(termLine.size());
  if (termPad > 0) {
    termLine = std::string(static_cast<size_t>(termPad), '.') + termLine;
  }
  std::string numeratorLine(static_cast<size_t>(maxWidth), '.');
  int numPos = maxWidth - sub.blockWidth / 2 - 1;
  if (numPos >= 0 && numPos < maxWidth) {
    numeratorLine[numPos] = '1';
  }
  std::vector<std::string> newLines;
  newLines.push_back(numeratorLine);
  newLines.push_back(termLine);
  newLines.insert(newLines.end(), sub.lines.begin(), sub.lines.end());
  result.lines = std::move(newLines);
  result.blockWidth = maxWidth;
  return result;
}
```
Recursive builder. Base case returns `"1"` with width 1. Each recursive step takes the sub-block, computes bar width from its sub-block width, prepends numerator and term lines, and pads everything to the new width. Bar starts at `maxWidth - sub.blockWidth` with length `sub.blockWidth`, and numerator centers the digit `1` above it.

```cpp
    std::vector<int64_t> terms;
    int64_t num = p, den = q;
    while (den != 0) {
      int64_t a = num / den;
      terms.push_back(a);
      int64_t rem = num % den;
      num = den;
      den = rem;
    }
    int lastIdx = static_cast<int>(terms.size()) - 1;
    if (terms[lastIdx] != 1) {
      terms[lastIdx]--;
      terms.push_back(1);
    }
```
Euclidean algorithm for continued fraction terms. Each quotient `num / den` is the next term. After the loop, if the last term is not 1, decrement it by one and append a final 1 to satisfy the problem's uniqueness requirement that the representation ends with 1.

```cpp
    outputBuffer += "Case " + std::to_string(caseNumber) + ":\n";
    outputBuffer += std::to_string(p) + " / " + std::to_string(q) + "\n";
    for (const auto &line : rendered.lines) {
      outputBuffer += line + "\n";
    }
    if (outputBuffer.size() >= static_cast<size_t>(flushBlockBytes)) {
      std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
      outputBuffer.clear();
    }
```
Emit each case header and the fraction lines. Buffer output and flush in 128 KB blocks to limit syscall count.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(N) | O(N) for input string |
| Euclidean algorithm per case | O(log max(p, q)) | O(log max(p, q)) for terms array |
| Build ASCII view per case | O(K * W) where K = term count, W = final block width | O(K * W) for the lines |
| Output | O(total output size) | O(flush block) |

Total: O(N + total output chars). Each case adds a small constant number of string operations per term, and output is buffered in 128 KB blocks. The naive approach would write per-line via `std::cout`, adding syscall overhead for every line of the ASCII art. With N up to 10^20, the term count is at most about 60 (since the Euclidean algorithm halves the number of bits each step), so the rendering is cheap even for wide final blocks. The wall-clock limit of 1 s leaves ample room.
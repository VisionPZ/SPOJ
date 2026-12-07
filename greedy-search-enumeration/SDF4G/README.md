# SDF4G — Praktikum 4 SDF G (SPOJ)

<https://www.spoj.com/problems/SDF4G/>

## Problem

List every non-negative integer up to `n` whose adjacent decimal digits differ by exact value `1`, sorted in ascending order. Follow each printed integer with a space, then print `AilafyuU` at the end of the line.

All single-digit integers from `0` to `9` satisfy this jumping-number property because they have no adjacent digit pairs.

Constraints and limits for the task:

| item | bound |
|---|---|
| upper bound `n` | no finite bound in the statement; kept as an exact decimal digit string |
| output format | space-terminated numbers, then `AilafyuU` on the same line |
| judge languages | C++, PyPy 3, C#, Julia (no Nim) |
| judge limit | 1000 ms, 1536 MB |

Scanning every integer from `0` to `n` spends almost all work rejecting non-jumping numbers when `n` reaches billions or larger, and a fixed-width integer type can overflow on a long bound.

Sample input and output:

```
15
```

```
0 1 2 3 4 5 6 7 8 9 10 12 AilafyuU
```

Up to `15`, single digits `0 .. 9` come first, then `10` and `12`, while `11`, `13`, `14`, and `15` fail the unit-difference rule.

## Idea

Keep the bound as text in `limitText`, strip its leading zeros, and grow valid numbers as digit strings. Seed `levelPrefixes` with the single digits `1 .. 9` that do not exceed the bound. Pop each prefix in turn, emit it, then append `lastDigit - 1` and `lastDigit + 1` when those digits stay inside `0 .. 9` and the child stays at or below the bound. The next level collects the children, so the walk is breadth-first and needs no sort.

`withinLimit` compares a child with the bound by length first and then by lexicographic order, which is numeric order for equal-length decimal strings without leading zeros. No multiplication, subtraction, or parse of the full bound happens, so a bound of any length is safe and `n = 0` needs no special branch beyond the empty seed.

Each emitted number followed by one space goes into `outputBuffer`, which flushes at `flushBlockBytes`. The final `AilafyuU` keeps its place on the same line.

## Why It Works

1. `0` is printed first because it has no adjacent digit pair and cannot take a positive digit without a leading zero.
2. `levelPrefixes` holds exactly the positive single digits `1 .. 9` that are at most the bound.
3. Every prefix keeps the jumping property because a child appends only `lastDigit - 1` or `lastDigit + 1`.
4. `withinLimit` rejects a child whose digit count is larger than the bound and otherwise compares the two strings, so an out-of-range child never enters the next level.
5. Prefixes of one length are expanded in ascending order, and every child of a smaller prefix is smaller than every child of a larger prefix, so each level is ascending and every level follows the previous one.

Key identifiers in the program:

| term | meaning |
|---|---|
| `limitText` | bound `n` as a decimal string with leading zeros removed |
| `isNegative` | flag for a negative input, which lies outside the statement |
| `levelPrefixes` | prefixes at the current digit length, already ascending |
| `childPrefixes` | prefixes built for the next digit length |
| `prefix` | current prefix whose children are generated |
| `lastDigit` | final character of `prefix`, which controls valid children |
| `candidate` | child string tested with `withinLimit` |
| `withinLimit` | length-then-lexicographic bound test |
| `outputBuffer` | byte buffer flushed at `flushBlockBytes` |

Worked trace on sample `n = 15`: the seed holds `1 .. 9`, all at most `15`. Emitting the first level writes `0 1 2 3 4 5 6 7 8 9` and builds children `10`, `12`, `21`, `23`, ...; the next level keeps only `10` and `12`, so the line closes with `10 12 AilafyuU`.

## Code

**Bound as text.** `readLimitText` skips leading whitespace, records a minus sign, and copies the significant digits into `limitText`, using `"0"` when every digit is a zero.

```cpp
static bool readLimitText(const std::string &data, std::string &limitText, bool &isNegative) {
  size_t pos = 0;
  while (pos < data.size() && data[pos] != '-' && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  isNegative = data[pos] == '-';
  if (isNegative) {
    pos++;
  }
  size_t start = pos;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    pos++;
  }
  size_t firstSignificant = start;
  while (firstSignificant < pos && data[firstSignificant] == '0') {
    firstSignificant++;
  }
  if (firstSignificant == pos) {
    limitText = "0";
  } else {
    limitText.assign(data, firstSignificant, pos - firstSignificant);
  }
  return true;
}
```

**Overflow-free bound test.** `withinLimit` accepts a shorter child, rejects a longer one, and compares equal lengths as text.

```cpp
static bool withinLimit(const std::string &candidate, const std::string &limitText) {
  if (candidate.size() != limitText.size()) {
    return candidate.size() < limitText.size();
  }
  return candidate <= limitText;
}
```

**Buffered writer.** `emitNumber` appends one number and one space, then `flushIfFull` drains `outputBuffer` once it reaches `flushBlockBytes`.

```cpp
static void flushIfFull(std::string &outputBuffer) {
  if (outputBuffer.size() >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void emitNumber(std::string &outputBuffer, const std::string &numberText) {
  outputBuffer.append(numberText);
  outputBuffer.push_back(' ');
  flushIfFull(outputBuffer);
}
```

**Breadth-first jumping generator.** The loop emits the current level in order and builds the next level from both legal digit steps.

```cpp
      childPrefixes.clear();
      for (size_t index = 0; index < levelPrefixes.size(); index++) {
        const std::string &prefix = levelPrefixes[index];
        emitNumber(outputBuffer, prefix);
        char lastDigit = prefix.back();
        if (lastDigit > '0') {
          std::string candidate = prefix;
          candidate.push_back(static_cast<char>(lastDigit - 1));
          if (withinLimit(candidate, limitText)) {
            childPrefixes.push_back(candidate);
          }
        }
        if (lastDigit < '9') {
          std::string candidate = prefix;
          candidate.push_back(static_cast<char>(lastDigit + 1));
          if (withinLimit(candidate, limitText)) {
            childPrefixes.push_back(candidate);
          }
        }
      }
      levelPrefixes.swap(childPrefixes);
```

## Complexity

| metric | cost |
|---|---|
| time | O(K * D) |
| space | O(W * D) |

Here `K` is the count of jumping numbers at most `n`, `D` is the digit length of the bound, and `W` is the widest level in `levelPrefixes`. Time is also O(S) in the output size `S` because each number is written once.

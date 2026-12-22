# LEXIPOS — Lexicographic position (SPOJ)

<https://www.spoj.com/problems/LEXIPOS/>

## Problem

The numbers 1 to N are written in decimal and sorted like dictionary words; the task is the 1-based position of K in that order.

Input starts with the number of test cases T. Each case is one line with the two integers N and K. Output is one line per case holding the position of K among the numbers 1 to N sorted as strings.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Upper bound N | 1 to 10^100, so at most 101 digits |
| Queried value K | 1 to N |
| Judge limit | 0.1 s, 1536 MB memory, 50000 B source |

The 101-digit N is the driving bound: the answer needs exact big-number arithmetic, not a 64-bit integer.

The sample case:

```
7
1 1
11 2
215 211
215 215
215 26
215 99
1000000000 999999999
```

```
1
4
126
130
135
215
1000000000
```

## Idea

Picture the numbers as words on a dictionary shelf: the lexicographic order is a preorder walk of a trie of decimal strings.

Every number that starts with a prefix p sits in one subtree of that trie. The position of K is the number of nodes visited before it plus one. Before K, the walk finishes every sibling subtree to the left of K's path and visits every ancestor of K. So the answer is the depth of K plus the sizes of those skipped subtrees.

A subtree size is easy to count by length. Take a prefix of length L and an N of n digits. Longer numbers with that prefix form full blocks of 10, 100, 1000, ... up to length n. The last block is clipped by N. The full part is a repunit (111...1), which is cheap in decimal.

The naive way sorts all N numbers, which costs O(N log N) string comparisons and is impossible for N near 10^100. The trie walk costs O(n) big-number additions per digit of K.

The takeaway: count whole subtrees, and the rank falls out of the path.

## Why It Works

1. Sorting decimal strings is exactly a preorder walk of a trie. Its root children are digits 1 to 9, and deeper children are 0 to 9.
2. A node for prefix p is visited before its whole subtree. So the nodes before K are the left sibling subtrees on K's path plus K's proper ancestors.
3. The numbers with prefix p of length L are blocks for each extra length j. Each block runs from p·10^j to p·10^j + 10^j − 1, intersected with 1 to N.
4. When L + j is below n every block is full, and 1 + 10 + ... + 10^(j−1) is the repunit 111...1 with j ones.
5. The block at L + j = n is the only clipped one. Its count is N − p·10^j + 1, clamped to the block.
6. Comparing p·10^j with N only compares p against the first L digits of N, so the whole test is a digit comparison.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `upperLength` | n, the digit count of N |
| `level` | i, the length of the current prefix on K's path |
| `siblingCount` | digits smaller than K's digit at this level, minus the forbidden leading zero |
| `repunit(length)` | 111...1 with that many ones, the count of a full family of blocks |
| `suffixLength` | n − i, digits left below the current prefix |

The table names the quantities in the walk.

A script trace for N = 215 and K = 211:

```
level 1 prefix '' digit 2: smaller siblings [1] add subtree count 111
level 2 prefix '2' digit 1: smaller siblings [0] add subtree count 11
level 3 prefix '21' digit 1: smaller siblings [0] add subtree count 1
ancestors before K: 2
rank 211 among 1..215 = 126 (sum of skipped subtrees + ancestors + 1)
```

The subtree 111 holds 1, 10 to 19 and 100 to 199; the answer matches the sample.

## Code

**Big-number addition.** Rank values can reach 10^100, so decimals are added digit by digit.

```cpp
static string addDecimal(const string &left, const string &right) {
  string result;
  int leftIndex = static_cast<int>(left.size()) - 1;
  int rightIndex = static_cast<int>(right.size()) - 1;
  int carry = 0;
  while (leftIndex >= 0 || rightIndex >= 0 || carry > 0) {
    int digitSum = carry;
    if (leftIndex >= 0) {
      digitSum += left[leftIndex] - '0';
      --leftIndex;
    }
    if (rightIndex >= 0) {
      digitSum += right[rightIndex] - '0';
      --rightIndex;
    }
    result.push_back(static_cast<char>('0' + digitSum % 10));
    carry = digitSum / 10;
  }
  reverse(result.begin(), result.end());
  size_t firstNonZero = 0;
  while (firstNonZero + 1 < result.size() && result[firstNonZero] == '0') {
    ++firstNonZero;
  }
  return result.substr(firstNonZero);
}
```

The loop runs once per digit, so one addition costs O(n) with n at most 102.

**Repeated repunit.** A repunit times a small digit is the digit repeated, with no carry.

```cpp
static void addRepeatedRepunit(string &total, int length, int times) {
  if (length <= 0 || times <= 0) {
    return;
  }
  string term(length, static_cast<char>('0' + times));
  total = addDecimal(total, term);
}
```

`times` is at most 9, so the repeated digit never overflows. A zero-length block adds nothing.

**Clipped block.** The one block that touches N is counted exactly.

```cpp
        addRepeatedRepunit(total, upperLength - level + 1, lessCount);
        if (equalCount) {
          int suffixLength = upperLength - level;
          string term = repunit(suffixLength);
          if (suffixLength > 0) {
            term = addDecimal(term, normalizeNumber(upper.substr(upperLength - suffixLength)));
          }
          term = addDecimal(term, "1");
          total = addDecimal(total, term);
        }
        addRepeatedRepunit(total, upperLength - level, greaterCount);
```

`lessCount` families are fully left of N, `greaterCount` families are fully right, and the equal family pays one suffix read.

**Input scan.** One buffer holds all of stdin and a digit scan walks it.

```cpp
  auto nextToken = [&]() -> string {
    while (scanPos < inputData.size() &&
           !isdigit(static_cast<unsigned char>(inputData[scanPos]))) {
      ++scanPos;
    }
    string token;
    while (scanPos < inputData.size() &&
           isdigit(static_cast<unsigned char>(inputData[scanPos]))) {
      token.push_back(inputData[scanPos]);
      ++scanPos;
    }
    return token;
  };
```

The scan skips any separator, so spaces, tabs, CRLF and blank lines all parse.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| Rank per case | O(n·m) digit operations | O(n) |
| Output | O(answer digits) | O(answer digits) |

Here n is the digit count of N and m the digit count of K, both at most 101.

| Measure | Big O |
|---|---|
| Time | O(T·n²) |
| Space | O(n) |

Sorting all numbers for comparison is O(N log N) string work, which is hopeless for N near 10^100.

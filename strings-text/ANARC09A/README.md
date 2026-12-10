# ANARC09A — Seinfeld (SPOJ)

<https://www.spoj.com/problems/ANARC09A/>

## Problem

For each non-empty string of braces (length up to 2000, even), print the minimum number of brace flips that make it stable (balanced). The input ends with a line of minus signs, and each answer is printed as `k. N`.

| item | bound |
|---|---|
| string length | up to 2000, even |
| datasets | until the `---` line |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
}{
{}{}{}
{{{}
---
```

Output:

```
1. 2
2. 0
3. 1
```

## Idea

Scan left to right keeping the number of unmatched `{`. A `}` with none open must be flipped to `{`, so count one change and leave one open. After the scan, the remaining `open` braces are all `{` and need `(open + 1) / 2` flips.

## Why It Works

1. Any prefix with more `}` than `{` needs a flip inside it; flipping the `}` to `{` is always optimal.
2. After the scan the string has `open` unmatched `{`, and flipping every other one from the end balances them, with a ceiling for odd counts.
3. The two counts together are the minimum because each flip fixes exactly one imbalance.

| term | meaning |
|---|---|
| `open` | unmatched opening braces so far |
| `changes` | flips counted so far |

## Code

```cpp
    for (int position = 0; position < length; position++) {
      if (line[position] == '{') {
        open++;
      } else if (open > 0) {
        open--;
      } else {
        changes++;
        open++;
      }
    }
    changes += (open + 1) / 2;
    std::printf("%d. %d\n", ++caseNumber, changes);
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(length) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(1) |

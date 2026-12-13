# TESSER - Finding the Tesserect (SPOJ)

<https://www.spoj.com/problems/TESSER/>

## Problem

A message made of `G`, `L` and `E` describes how neighbouring hill heights must relate: `G` means the next height is greater, `L` means less, `E` means equal. For each test case, decide whether some run of consecutive hills matches the message, and print `YES` or `NO`.

| item | bound |
|---|---|
| cases T | up to 100000 |
| hills N | up to 100000 |
| heights | 1 to 1000000000 |
| message length M | 1 to N-1 |

Sample:

```
1
5
1 2 3 4 1
GGL
```

Output:

```
YES
```

## Idea

Replace the hills with the string of comparisons between neighbours: `G`, `L` or `E`. The message then is a plain substring to find in that comparison string, so the task is a pattern search answered by KMP (Knuth-Morris-Pratt), which scans the comparisons once and never re-reads a matched prefix.

The naive way tests the message at every window and can rescan M symbols per window, so an all-equal array with a message of many `E` symbols costs O(N·M). KMP keeps the longest matched prefix, so each comparison moves the scan forward by a bounded amount, for O(N + M) per case.

## Why It Works

1. A window of M+1 hills matches the message exactly when its M neighbour comparisons equal the message, symbol for symbol.
2. So the question is whether the message occurs in the comparison string.
3. The failure table stores, for every message prefix, the longest proper prefix that is also a suffix.
4. On a mismatch the scan falls back along the failure table, keeping every match that can still grow.
5. No start position is skipped: a fallback only drops prefixes that already failed, so a found occurrence is real and a missed one is impossible.
6. The failure table costs O(M), the scan costs O(N), and the stored state is O(N + M).

| term | meaning |
|---|---|
| comparison | `G`, `L` or `E` between two neighbouring heights |
| failure table | longest proper prefix-suffix length of every message prefix |
| matched | length of the message prefix currently matched |

Worked example: heights `1 2 3 4 1` give comparisons `G G L L`. The message `G G L` occurs at position 0, so the window `1 2 3 4` answers `YES`.

## Code

Hills become one comparison per adjacent pair:

```cpp
      if (currentHeight > previousHeight) {
        comparisons.push_back('G');
      } else if (currentHeight < previousHeight) {
        comparisons.push_back('L');
      } else {
        comparisons.push_back('E');
      }
```

The failure table of the message:

```cpp
      while (fallback > 0 && pattern[index] != pattern[fallback]) {
        fallback = static_cast<std::size_t>(failureTable[fallback - 1]);
      }
      if (pattern[index] == pattern[fallback]) fallback++;
      failureTable[index] = static_cast<int>(fallback);
```

The scan over the comparisons, with the fallback that keeps partial matches:

```cpp
      while (matched > 0 && comparison != pattern[matched]) {
        matched = static_cast<std::size_t>(failureTable[matched - 1]);
      }
      if (comparison == pattern[matched]) matched++;
      if (matched == pattern.size()) {
        found = true;
        break;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + M) | O(N + M) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) |

The naive window check is O(N·M) per case in the worst legal shape.

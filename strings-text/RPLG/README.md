# RPLG — Goto & labels (SPOJ)

https://www.spoj.com/problems/RPLG/

## Problem

Given `T` scenarios, each containing `N` lines of source code, sum the number of lines strictly between each `goto <label>;` statement and its corresponding `<label>:` definition. Labels are case-sensitive ASCII letter strings (`a-z`, `A-Z`) and both labels and `goto` statements may have leading indentation.

| Parameter | Constraint |
| --- | --- |
| `N` | `1 <= N <= 10000` |
| Line length | `1 <= len(S) <= 1000` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Output one line per scenario in the format `Scenario #i: <sum>`, where `i` is 1-indexed.

Sample input:

```text
3
6
A:
      SPACES will InDeNt the CoDe
      No TaBs ArE iN the >> test << data
goto A;
B:
goto B;
7
B:
A:
cin >> n;
    if(n<0) then
       goto A;
    else
       goto B;
7
       A:
         TumbaBicho:
           printf("goto TumbaBicho");
       printf("goto TumbaBicho");
     goto TumbaBicho;
AA:
           goto A;
```

Sample output:

```text
Scenario #1: 2
Scenario #2: 7
Scenario #3: 7
```

## Idea

Think of a book index that records only the latest page number where each heading appeared. As we scan each line from top to bottom, we trim surrounding whitespace and only inspect lines ending in `:` or `;`. A valid label updates its line index in a hash table, while a valid `goto` looks up its label and adds `lineIndex - labelIndex - 1` to the running total.

## Why It Works

1. Leading and trailing spaces, tabs, and carriage returns do not change whether a line is a standalone label or `goto` statement, so trimming isolates the exact syntax.
2. Checking the final character first skips ordinary lines in constant time, and matching `goto` followed by whitespace before an all-letter identifier rejects decoys such as `printf("goto TumbaBicho");`.
3. Label comparison checks exact bytes after matching a 64-bit mixed hash, so uppercase and lowercase labels stay distinct and long shared prefixes never misidentify a label.
4. Storing each label as `(startPos, labelLen)` into the input buffer avoids per-line string allocations and resets the table across scenarios in `O(1)` time using a generation stamp.

## Code

The solution in [solution.nim](solution.nim) reads all of stdin in chunks, scans lines with `memchr`, stores label positions in a stamp-reset open-addressing hash table keyed by slice offset and length, and writes buffered output in `256 KiB` blocks.

Key helpers:

- `hashLabel`: mixes 8-byte chunks and any tail bytes with SplitMix64 avalanche and mixes in the slice length.
- `setLabelLine` and `findLabelLine`: perform open-addressing lookup and insertion with `memcmp` exact verification.
- `allAsciiLetters`: checks `uint8((ch or 32) - 97) < 26` for strict `a-z` / `A-Z` validation.
- `appendScenarioResult`: formats `Scenario #i: sum` directly into the output buffer without modulo or integer-to-string allocations.

## Complexity

Let `S` be the total input size in bytes across all scenarios, and `L <= N` be the maximum number of distinct labels in a scenario.

- Time: `O(S)` expected time, since each byte is scanned a constant number of times and hash table lookups and updates run in expected `O(1)` hash checks plus exact byte verification.
- Space: `O(S + L)` bytes to hold the input buffer and the reusable hash table slots (`O(L)` entries storing offsets instead of copied label strings).

# ADV04G1 — Regular expressions (Hard) (SPOJ)

<https://www.spoj.com/problems/ADV04G1/>

## Problem

Each test case gives a lowercase string `S` of length `L` and `n` regular expressions `R_i`. Every pattern contains only lowercase letters `a`–`z` and optional single-letter quantifiers `?`, `*`, and `+`.

For each pattern, print the leftmost matching substring of `S`. Break ties among matches at the same start index by choosing the longest substring. Print an empty line for an empty match, or `-1` if no substring matches.

The constraints satisfy `1 ≤ T ≤ 100`, `1 ≤ n ≤ 10`, `1 ≤ L ≤ 200`, and `1 ≤ |R_i| ≤ 100`.

## Idea

Parse each pattern into `K ≤ |R_i|` atoms `(atomChar[j], atomKind[j])`, where `atomKind` encodes the quantifier on a single letter.

The table below lists all four atom kinds and their allowed transitions from state `j` to state `j + 1`.

| `atomKind` | Quantifier | Epsilon `j → j + 1` | Match `c`: `j → j + 1` | Match `c`: `j + 1 → j + 1` |
| --- | --- | --- | --- | --- |
| `0` | none | no | yes | no |
| `1` | `?` | yes | yes | no |
| `2` | `*` | yes | yes | yes |
| `3` | `+` | no | yes | yes |

Every atom consumes one letter per character step and advances at most one state on an epsilon move.

Instead of restarting at every start index, run one left-to-right dynamic program over positions `pos = 0 .. L`. Store in `curStart[j]` the smallest start index `s ≤ pos` where `S[s .. pos - 1]` matches atoms `0 .. j - 1`. Use `Unreachable` when no such start index exists.

At each `pos`, set `curStart[0] = pos` and push epsilon moves through `?` and `*` atoms. Check `curStart[atomCount]` to update `(bestStart, bestEnd)`. Then consume `S[pos]` into `nextStart`, and stop early if every active state exceeds `bestStart`.

```mermaid
flowchart LR
  S0["state j"] -->|"epsilon (? or *)"| S1["state j + 1"]
  S0 -->|"char c"| S1
  S1 -->|"char c (* or +)"| S1
```

Self-loops on state `j + 1` represent repeated copies of `*` and `+` atoms without backtracking.

## Why It Works

Suppose two start indices `s1 < s2` reach state `j` at position `pos`. Any suffix driving state `j` to `K` accepts both substrings. Because `s1` starts further left, keeping only the minimum start index in `curStart[j]` is exact.

All epsilon transitions move strictly forward from `j` to `j + 1`. One increasing loop over `j` therefore computes the full epsilon closure at each position.

Because `pos` rises from `0` to `L`, `finishStart <= bestStart` keeps the leftmost start and extends `bestEnd` to the longest match. Once every `nextStart[j]` (`j ≥ 1`) exceeds `bestStart`, no later position can improve the answer.

Empty matches need no special case. For all-nullable patterns, `curStart[atomCount]` hits `0` at `pos = 0` and records `[0, 0)`. A longer match starting at `0` then replaces `bestEnd`.

## Code

The core loop parses each pattern into atoms, runs the minimum-start DP with early termination, and prints the matched slice or `-1`.

```nim
      var atomCount = 0
      var patIdx = patStart
      while patIdx < patEnd:
        let letter = rawInput[patIdx]
        patIdx += 1
        var kind = 0'u8
        if patIdx < patEnd:
          let modifier = rawInput[patIdx]
          if modifier == '?':
            kind = 1'u8
            patIdx += 1
          elif modifier == '*':
            kind = 2'u8
            patIdx += 1
          elif modifier == '+':
            kind = 3'u8
            patIdx += 1
        atomChar[atomCount] = letter
        atomKind[atomCount] = kind
        atomCount += 1

      for j in 0 .. atomCount:
        curStart[j] = Unreachable

      var bestStart = Unreachable
      var bestEnd = -1'i32

      for pos in 0 .. textLen:
        curStart[0] = int32(pos)
        for j in 0 ..< atomCount:
          let kind = atomKind[j]
          if kind == 1'u8 or kind == 2'u8:
            let prevStart = curStart[j]
            if prevStart < curStart[j + 1]:
              curStart[j + 1] = prevStart

        let finishStart = curStart[atomCount]
        if finishStart < Unreachable and finishStart <= bestStart:
          bestStart = finishStart
          bestEnd = int32(pos)

        if pos == textLen:
          break

        let currentChar = rawInput[textStart + pos]
        for j in 1 .. atomCount:
          nextStart[j] = Unreachable

        var minActive = Unreachable
        for j in 0 ..< atomCount:
          if atomChar[j] == currentChar:
            let enterStart = curStart[j]
            var bestNext = nextStart[j + 1]
            if enterStart < bestNext:
              bestNext = enterStart
            if atomKind[j] >= 2'u8:
              let stayStart = curStart[j + 1]
              if stayStart < bestNext:
                bestNext = stayStart
            nextStart[j + 1] = bestNext
            if bestNext < minActive:
              minActive = bestNext

        if minActive > bestStart:
          break

        swap(curStart, nextStart)

      if bestStart == Unreachable:
        outputBuffer.add("-1\n")
      else:
        let sliceStart = textStart + int(bestStart)
        let sliceEnd = textStart + int(bestEnd)
        for i in sliceStart ..< sliceEnd:
          outputBuffer.add(rawInput[i])
        outputBuffer.add('\n')
```

The implementation reuses the same buffers across all queries and flushes output in `262144`-byte chunks.

## Complexity

Each query parses `R_i` in `O(|R_i|)` time and runs at most `L + 1` steps of `O(K)` work (`K ≤ |R_i|`). Worst-case time complexity is `O(T * n * L * K)`, at most `2 × 10^7` inner iterations with zero backtracking. Space complexity is `O(total input + max |R_i|)` for the input buffer and reusable DP arrays.

# SHORTCIR — Shortest Circuit Evaluation (SPOJ)

<https://www.spoj.com/problems/SHORTCIR/>

## Problem

Each test case gives a Boolean expression in conjunctive normal form (CNF) or disjunctive normal form (DNF) with distinct variables. Each variable also has a probability of being true. Find the fixed variable order that minimizes the expected number of evaluations under short-circuit rules.

Input starts with the test count `t`. Each test case has one expression line using `and`, `or`, `not`, parentheses, and lowercase variable names.

Then one line `s p` gives the true probability `p` for each variable `s`. Output one line per case with the minimum expected count rounded to six decimals.

The bounds from the statement and judge page:

| Item | Bound |
|---|---|
| Test cases `t` | `1 <= t <= 50` |
| Expression length | up to `30000` characters |
| Distinct variables `n` | up to `1000` |
| Variable name length | up to `5` lowercase letters |
| Probability `p` | `0 < p < 1` |
| Judge limits | `609 ms`, `50000 B` source cap |

The `30000` character expression bound and `1000` variable bound drive both parsing and floating-point stability.

The sample case:

```
3
(a and b) or c
a 0.3
b 0.4
c 0.5
(a or b) and (not d or c)
a 0.5
b 0.3
c 0.8
d 0.25
ab or bc or cd
ab 0.3
bc 0.1
cd 0.2
```

```
1.650000
2.280000
2.260000
```

## Idea

Think of checking locked doors in a hallway until one key opens the way out. Try the cheapest door with the best chance of ending the search first.

The program parses each expression into a flat tree of `AND` and `OR` nodes with negations pushed onto leaves. At every node, it evaluates each child's expected cost and short-circuit probability (the chance that child fixes the parent's answer). It sorts children by `expectedCost / shortCircuitProb` in ascending order using `ln(expectedCost) - ln(shortCircuitProb)` so tiny probabilities never underflow.

Checking all `n!` permutations grows past `10^2500` orders at `n = 1000`. Grouping clauses and sorting by that ratio solves each test case in `O(n log n)` time.

## Why It Works

Four facts guarantee an exact optimal answer.

1. In a CNF or DNF formula, each variable appears once, so events across different clauses are independent.
2. Moving the last variable of a clause ahead of any unfinished clause strictly lowers expected evaluations. Thus a clause-grouped order always achieves the minimum.
3. Within one clause of `AND` (or `OR`) literals, each literal costs `1`. Swapping two adjacent literals keeps the tail multiplier fixed, so higher short-circuit probability goes first.
4. Across clauses, swapping adjacent clauses `A` and `B` compares `costA + (1 - scA) * costB` against `costB + (1 - scB) * costA`. That reduces to `costA / scA <= costB / scB`.

The main terms used at each node:

| Term | Meaning |
|---|---|
| `scProb` | Chance a child ends its parent (`P(false)` for `AND`, `P(true)` for `OR`) |
| `contProb` | Chance evaluation continues (`1 - scProb`) |
| `expectedCost` | Expected variable evaluations when running a node to completion |
| `ratioKey` | `ln(expectedCost) - ln(scProb)`, finite even when `scProb` underflows |
| `reachProb` | Product of `contProb` over earlier children in sorted order |

Sorting by `ratioKey` orders clauses accurately across thousands of orders of magnitude.

A worked trace on the three sample cases:

```
expr=(a and b) or c root=or
  clause ['c']: E=1.0000 sc=0.5000 E/sc=2.0000 reach=1.0000 add=1.0000
  clause ['a', 'b']: E=1.3000 sc=0.1200 E/sc=10.8333 reach=0.5000 add=0.6500
  total=1.650000
expr=(a or b) and (not d or c) root=and
  clause ['a', 'b']: E=1.5000 sc=0.3500 E/sc=4.2857 reach=1.0000 add=1.5000
  clause ['c', 'not d']: E=1.2000 sc=0.0500 E/sc=24.0000 reach=0.6500 add=0.7800
  total=2.280000
expr=ab or bc or cd root=or
  clause ['ab']: E=1.0000 sc=0.3000 E/sc=3.3333 reach=1.0000 add=1.0000
  clause ['cd']: E=1.0000 sc=0.2000 E/sc=5.0000 reach=0.7000 add=0.7000
  clause ['bc']: E=1.0000 sc=0.1000 E/sc=10.0000 reach=0.5600 add=0.5600
  total=2.260000
```

Each traced total matches the sample output to six decimal places.

## Code

**Bulk input and hash lookup.** The scanner reads stdin once and hashes variable slices without copying strings.

```nim
proc hashWord(inputData: string, wordStart, wordLen: int): uint32 =
  var h = 2166136261'u32
  for i in 0 ..< wordLen:
    h = h xor uint32(ord(inputData[wordStart + i]))
    h = h * 16777619'u32
  h = h xor (h shr 16)
  h = h * 2246822507'u32
  h = h xor (h shr 13)
  h = h * 3266489909'u32
  h = h xor (h shr 16)
  return h
```

The loop runs over `wordLen` bytes, usually five or fewer. Mixing FNV-1a output prevents clustering on similar variable names. This step runs in `O(wordLen)` time with zero heap allocations.

**Iterative flattening with De Morgan pushdown.** An explicit stack pushes `not` down to leaves and merges adjacent matching operators.

```nim
      taskStack.add(FlattenTask(rawIdx: rootRaw, parentFlat: -1, negated: false))
      while taskStack.len > 0:
        let task = taskStack[taskStack.len - 1]
        taskStack.setLen(taskStack.len - 1)
        let rk = rawKind[task.rawIdx]
        if rk == kindNot:
          taskStack.add(FlattenTask(rawIdx: rawLeft[task.rawIdx], parentFlat: task.parentFlat, negated: not task.negated))
        elif rk == kindVar:
          let vid = rawVar[task.rawIdx]
          varNeg[vid] = task.negated
          if task.parentFlat >= 0:
            appendEdge(task.parentFlat, true, vid)
        else:
          var effKind = rk
          if task.negated:
            effKind = if rk == kindAnd: kindOr else: kindAnd
          var targetFlat = task.parentFlat
          if targetFlat < 0 or flatKind[targetFlat] != effKind:
            targetFlat = int32(flatKind.len)
            flatKind.add(effKind)
            headEdge.add(-1)
            if task.parentFlat >= 0:
              appendEdge(task.parentFlat, false, targetFlat)
          taskStack.add(FlattenTask(rawIdx: rawRight[task.rawIdx], parentFlat: targetFlat, negated: task.negated))
          taskStack.add(FlattenTask(rawIdx: rawLeft[task.rawIdx], parentFlat: targetFlat, negated: task.negated))
```

The loop visits each raw syntax node once, avoiding call-stack overflow on deeply nested parentheses. Every parent index stays smaller than its child indices, so reverse iteration gives a valid bottom-up order. Total cost is linear in the token count.

**Log-ratio sorting and cancellation-free sums.** Each flat node sorts its children by `ratioKey` and accumulates expectations from non-negative terms.

```nim
          childItems.sort(compareChildStat)

          var expectedCost = 0.0
          var reachProb = 1.0
          var scProbSum = 0.0
          var logContSum = 0.0
          for i in 0 ..< childItems.len:
            let item = childItems[i]
            expectedCost += reachProb * item.cost
            scProbSum += reachProb * item.scProb
            reachProb *= item.contProb
            logContSum += item.logCont
```

The loop runs over the node's children in optimal evaluation order. Summing `reachProb * item.scProb` avoids subtracting near-equal numbers when `reachProb` sits close to `1`. A log-sum-exp fallback handles `logScTotal` if `scProbSum` underflows to zero.

**Block-buffered output.** One `256 KiB` buffer collects formatted lines and flushes in blocks.

```nim
    if outputLength + 64 > flushBlockBytes:
      flushOutput()
    let written = int(formatDoubleC(cast[cstring](addr formatBuffer[0]), culong(64), "%.6f", answer))
    for i in 0 ..< written:
      outputBuffer[outputLength] = formatBuffer[i]
      inc outputLength
    outputBuffer[outputLength] = '\n'
    inc outputLength
```

The check guarantees room for each formatted number and newline before writing. Using `snprintf` produces exact six-decimal rounding matching IEEE 754 rules. A final `flushOutput()` call writes any remaining bytes.

## Complexity

Per-test-case costs split into four linear or log-linear phases.

| Phase | Time | Space |
|---|---|---|
| Bulk input scan | `O(L)` | `O(L)` total input |
| Shunting-yard and flatten | `O(L)` | `O(L)` reusable arrays |
| Child sorting and DP | `O(n log n)` | `O(n)` reusable arrays |
| Buffered output | `O(t)` | `256 KiB` fixed buffer |

Here `L` is the expression length and `n` is the variable count.

The overall asymptotic bounds across `t` test cases:

| Measure | Big O |
|---|---|
| Time | `O(t * (L + n log n))` |
| Space | `O(total input + L + n)` |

Brute-forcing all variable orders takes `O(t * n! * n)`, while ratio sorting finishes linearly in expression size plus `n log n` sorting work.

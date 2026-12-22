# BTCODE_H — Trie Expectation (SPOJ)

Problem URL: https://www.spoj.com/problems/BTCODE_H/

## Problem

You start with an empty binary trie (a prefix tree over digits `0` and `1`) holding only a root node. You insert `N` independent random binary words of length `L`, allowing repeats, and ask for the expected node count.

The first input line gives an integer `t`. Each of the next `t` lines gives two integers `N` and `L`. For each test case, print the expected number of nodes rounded to two decimal places, always showing two digits after the decimal point.

The table below lists the input limits and judge constraints.

| Parameter | Value |
| --- | --- |
| Test cases `t` | $1 \le t \le 25$ |
| Words `N` | $1 \le N \le 300$ |
| Word length `L` | $1 \le L \le 300$ |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Because `N` and `L` stay at most 300, the answer stays between `2.00` and `87864.06`.

Sample input:

```text
2
1 3
2 2
```

Sample output:

```text
4.00
4.25
```

## Idea

Count each possible trie node like checking whether a mailbox ever receives a letter. The root always exists, and each of the $2^d$ nodes at depth $d$ exists if at least one word matches that $d$-bit prefix.

By linearity of expectation (the expected sum equals the sum of expectations), add the existence probability of every depth from `1` through `L`. That takes $O(L)$ levels with an alternating binomial series for deep levels instead of enumerating all $(2^L)^N$ word tuples.

One short sum replaces an exponential search and avoids precision collapse at large depths.

## Why It Works

1. At depth $d$ ($1 \le d \le L$), there are $2^d$ distinct binary prefixes.
2. Each random word hits one fixed prefix of length $d$ with probability $p = 2^{-d}$, so it misses with probability $1 - p$.
3. Because all $N$ words are independent, all words miss that prefix with probability $(1 - p)^N$.
4. The node exists with probability $1 - (1 - p)^N$, so depth $d$ contributes $2^d \bigl(1 - (1 - p)^N\bigr)$ nodes on average.
5. In 64-bit floating point, `1.0 - p` rounds to `1.0` once $d \ge 54$, turning the direct formula into zero.
6. Expanding by the binomial theorem cancels the factor $2^d$ and gives an alternating series that converges rapidly for $d \ge 10$:

$$2^d \bigl(1 - (1 - p)^N\bigr) = \sum_{k=1}^{N} (-1)^{k-1} \binom{N}{k} p^{k-1}$$

The formula table defines each term in the sum.

| Symbol | Meaning |
| --- | --- |
| $N$ | Number of inserted binary words |
| $L$ | Length of each binary word |
| $d$ | Depth of a node below the root, from $1$ to $L$ |
| $p$ | Single-word prefix hit probability, equal to $2^{-d}$ |
| $2^d$ | Total distinct binary prefixes at depth $d$ |
| $1 - (1 - p)^N$ | Probability that at least one word hits a fixed prefix |

At depth $d \ge 10$, every term shrinks by a factor below $Np / k < 0.3 / k$, so the series stops quickly with full precision.

The table below traces the second sample case, $N = 2$ and $L = 2$.

| Depth $d$ | Nodes $2^d$ | Miss $(1 - p)^N$ | Exists $1 - (1 - p)^N$ | Expected Nodes | Running Total |
| --- | --- | --- | --- | --- | --- |
| 0 | 1 | 0.000000 | 1.000000 | 1.000000 | 1.000000 |
| 1 | 2 | 0.250000 | 0.750000 | 1.500000 | 2.500000 |
| 2 | 4 | 0.562500 | 0.437500 | 1.750000 | 4.250000 |

The running total ends at `4.250000`, which prints as `4.25`.

The output uses round-half-to-even via `snprintf` with `"%.2f\n"`. Across all pairs in $[1, 300]^2$, only $(N, L) = (2, 3)$ lands on an exact half-cent boundary ($6.125$), and it rounds to `6.12`.

## Code

`expectedTrieNodes` computes the root plus one contribution per depth from `1` to `wordLength`. It switches from exact binary exponentiation to the alternating binomial series past `exactPowerDepth` (`9`) so `1.0 - prefixProbability` never collapses at large depths.

```nim
proc expectedTrieNodes(wordCount: int, wordLength: int): float64 =
  var expectedTotal = 1.0
  var prefixProbability = 1.0
  var levelCapacity = 1.0
  for depth in 1 .. wordLength:
    prefixProbability = prefixProbability * 0.5
    levelCapacity = levelCapacity * 2.0
    var levelExpected = 0.0
    if depth <= exactPowerDepth:
      let missProbability = powerFloat(1.0 - prefixProbability, wordCount)
      levelExpected = levelCapacity * (1.0 - missProbability)
    else:
      var seriesSum = float64(wordCount)
      var seriesTerm = float64(wordCount)
      for termIndex in 2 .. wordCount:
        seriesTerm = -seriesTerm * float64(wordCount - termIndex + 1) * prefixProbability / float64(termIndex)
        let nextSum = seriesSum + seriesTerm
        if nextSum == seriesSum:
          break
        seriesSum = nextSum
      levelExpected = seriesSum
    expectedTotal = expectedTotal + levelExpected
  return expectedTotal
```

`appendFormattedLine` formats each floating-point result with two fixed decimal digits into a stack buffer and copies it into `outputBuffer`. The driver flushes `outputBuffer` in blocks of `flushBlockBytes` bytes and once more at EOF.

```nim
proc appendFormattedLine(outputBuffer: var string, value: float64, formatBuffer: var array[formatBufferBytes, char]) =
  let writtenCount = int(cSnprintf(cast[cstring](addr formatBuffer[0]), csize(formatBufferBytes), "%.2f\n", cdouble(value)))
  for charIndex in 0 ..< writtenCount:
    outputBuffer.add(formatBuffer[charIndex])
```

`powerFloat` computes `(1.0 - prefixProbability)^wordCount` with binary exponentiation in $O(\log N)$ multiplications for the shallow depths `1` through `9`.

```nim
proc powerFloat(baseValue: float64, exponentValue: int): float64 =
  var resultValue = 1.0
  var currentBase = baseValue
  var remainingExponent = exponentValue
  while remainingExponent > 0:
    if (remainingExponent and 1) == 1:
      resultValue = resultValue * currentBase
    currentBase = currentBase * currentBase
    remainingExponent = remainingExponent shr 1
  return resultValue
```

## Complexity

The table reports time and space costs for test count `t`, word count `N`, and word length `L`.

| Phase | Time | Space |
| --- | --- | --- |
| Read input into `inputData` | $O(\text{input bytes})$ | $O(\text{input bytes})$ |
| Shallow depths (`1 .. 9`) | $O(t \log N)$ | $O(1)$ |
| Deep depths (`10 .. L`) | $O(t \cdot L \cdot N)$ worst case | $O(1)$ |
| Buffered output formatting | $O(t)$ | $O(1)$ bounded by `flushBlockBytes` |
| Total | $O(t \cdot L \cdot N)$ worst case | $O(\text{input bytes})$ |

Each binomial series stops as soon as `nextSum == seriesSum`, so deep levels perform far fewer than `N` steps in practice. The naive approach enumerates $(2^L)^N$ word tuples, which explodes beyond reach even for tiny inputs.

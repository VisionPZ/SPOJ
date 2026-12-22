# WINGOLD — Win gold medal (SPOJ)

<https://www.spoj.com/problems/WINGOLD/>

## Problem

Each of $n$ players attempts up to $m$ levels in sequence. A player clears each level independently with probability $p$ and stops at the first failure. The statement states that clearing exactly $k$ levels has probability $p^k (1 - p)$.

A single player wins the gold medal when no other player reaches the same maximum level. Two or more tied leaders award no medal.

Given $T$ test cases, print the medal probability rounded to four decimal places. Constraints satisfy $T < 10000$, $n < 1000$, $m < 100$, and $0 \le p \le 1.0$.

## Idea

One player wins alone only if every other player clears strictly fewer levels. All $n$ players are identical and independent, so symmetry multiplies one player's win probability by $n$.

Sum over every winning level count $k$ from $1$ to $m$. For a fixed $k$, the winner clears exactly $k$ levels with probability $p^k (1 - p)$. Each of the $n - 1$ other players clears fewer than $k$ levels with probability $1 - p^k$.

$$P(\text{gold medal}) = n \sum_{k=1}^{m} p^k (1 - p) (1 - p^k)^{n - 1}$$

When $p \in \{0, 1\}$, every term vanishes and the answer is `0.0000`. Evaluating the same sum for $n = 1$ gives $p - p^{m+1}$ without a separate branch.

The table below shows how the statement example matches this sum.

| Input $(p, n, m)$ | Exact sum | Output |
| --- | --- | --- |
| `(0.43, 3, 2)` | `0.448964506614` | `0.4490` |
| `(0.5, 3, 4)` | `0.624389648438` | `0.6244` |
| `(0.2, 3, 4)` | `0.418395350630` | `0.4184` |
| `(0.1, 4, 5)` | `0.301355865727` | `0.3014` |
| `(0.9, 3, 3)` | `0.027533846700` | `0.0275` |
| `(1.0, 4, 4)` | `0.000000000000` | `0.0000` |

Every row rounds to the exact four-decimal output in the problem statement.

## Why It Works

Events "player $i$ uniquely attains the maximum at $k$ levels" are mutually exclusive for all pairs $(i, k)$. Summing over $k = 1 \dots m$ and multiplying by $n$ counts every winning outcome once.

The statement explicitly models a player's level count with the geometric probability $p^k (1 - p)$. Under that distribution, the probability of clearing fewer than $k$ levels equals $(1 - p) \sum_{j=0}^{k-1} p^j = 1 - p^k$.

For $n \ge 2$, the term $k = 0$ equals $0$ because $(1 - p^0)^{n-1} = 0$. The solver parses decimal input via an integer mantissa and an exact power-of-ten table up to $10^{22}$. That avoids repeated multiplication by `0.1`, which would introduce rounding drift on exact binary midpoints such as `0.09375`.

Formatting delegates directly to C `snprintf` with `%.4f`. That matches IEEE-754 binary round-half-to-even exactly, including midpoints such as `0.15 2 1` (`0.2167`). Output writes into a fixed byte buffer and flushes in 256 KiB chunks.

## Code

The helper below raises `1 - p^k` to `n - 1` by binary exponentiation.

```nim
proc powInt(baseVal: float64, exponent: int): float64 {.inline.} =
  var resultVal = 1.0
  var factor = baseVal
  var remaining = exponent
  while remaining > 0:
    if (remaining and 1) != 0:
      resultVal *= factor
    factor *= factor
    remaining = remaining shr 1
  return resultVal
```

The main loop reads each test case, updates `p^k` incrementally, and buffers the rounded result.

```nim
    let clearProb = readFloat(inputData, pos)
    let playerCount = readInt(inputData, pos)
    let levelCount = readInt(inputData, pos)
    var answer = 0.0
    if clearProb > 0.0 and clearProb < 1.0:
      let failProb = 1.0 - clearProb
      var levelPower = 1.0
      var totalProb = 0.0
      let otherPlayers = playerCount - 1
      for k in 1 .. levelCount:
        levelPower *= clearProb
        if levelPower == 0.0:
          break
        totalProb += levelPower * failProb * powInt(1.0 - levelPower, otherPlayers)
      answer = float64(playerCount) * totalProb
    appendFourDecimals(outputBuf, answer)
```

## Complexity

Each test case runs at most $m$ loop steps. Each step computes one binary exponentiation in $O(\log n)$ multiplications.

- Time: $O(T \cdot m \log n)$. At $T = 9999$, $m = 99$, and $n = 999$, Nim finishes in about 21 ms against a 1000 ms limit.
- Space: $O(1)$ auxiliary working memory per test case, plus $O(\text{input size})$ for buffered stdin and a 256 KiB output buffer.

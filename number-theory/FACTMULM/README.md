# FACTMULM — Product of factorials (medium) (SPOJ)

https://www.spoj.com/problems/FACTMULM/

## Problem

Given up to 10 integers `n`, compute the product `1! * 2! * ... * n!` modulo a fixed 80-digit prime `p`.
The modulus is `p = 63303212889375877567328165411288303907410870625225931671654121339922293885519921`.

Input starts with `T`, the number of queries.
Each of the next `T` lines holds one positive integer `n`.
Output `T` lines in the format `Case i: answer`, with `i` starting at `1`.

This table lists the stated limits for the problem.

| Item | Value |
| --- | --- |
| Queries `T` | `1 <= T <= 10` |
| Input integer `n` | `1 <= n <= 10^8` |
| Modulus `p` | 80-digit prime (266 bits) |
| Time limit | `2s-3.5s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output below show the exact format.

Sample input:
```text
7
1
5
100
429
1000
1000000
100000000
```

Sample output:
```text
Case 1: 1
Case 2: 34560
Case 3: 30320185692040509343149810686654647278680728299485184027723296362520679295668953
Case 4: 49116522183503229678644619968184124916695876848076217702050317922528502280661110
Case 5: 38310494067749735972957877453766730719859042112664856832928508845605975573300554
Case 6: 59623175509081913319809873890125269865036398088611331352359071382248773213856402
Case 7: 43046234475587180053977224639514165196068475389708692929440906111909653614719387
```

## Idea

Think of checkpoints like mileposts on a long highway.
You jump to the nearest milepost and walk only the short remaining distance.

We store `400` precomputed pairs `(m! mod p, sf(m) mod p)` at every multiple of `250000`, where `sf(m)` is the product of the first `m` factorials.
Each query picks the closer neighbor, walks forward or backward at most `125000` steps, and uses 5-word Montgomery multiplication (modular math without division).
Walking from `1` to `10^8` per query takes up to `10^9` steps.
That is far slower than walking at most `1.25 * 10^6` steps.

The fixed mileposts turn a `10^8`-step loop into a short walk from the nearest stored pair.

## Why It Works

1. The modulus `p` is prime and fits in `266` bits, so five `64`-bit words (`320` bits) hold every residue with `54` bits to spare.
2. Each stored pair uses base `89`, so one value takes `41` printable characters (`89^41 > p`) and one pair takes `82` characters.
3. Checkpoint `0` holds `(0!, sf(0)) = (1, 1)` directly in code, and checkpoints `1` through `400` cover `250000` to `100000000`.
4. When `remainder <= halfStep`, stepping forward multiplies the running factorial by each factor and multiplies the running answer by that factorial.
5. When `remainder > halfStep`, stepping backward from `anchorN = m` uses `sf(n) = sf(m) * denom * (m!)^(-d) mod p` with `d = m - n`.
6. Each factor satisfies `k <= 10^8 < 2^27`, so two consecutive raw multiplications keep the value under `p * 10^16 < 2^319 < 2^320`.
7. Reducing the running factorial every second step preserves exact Montgomery input bounds because `a * b < p * 2^320`.

This table defines the terms in the forward and backward formulas.

| Term | Meaning |
| --- | --- |
| `sf(n)` | Product `1! * 2! * ... * n! mod p` |
| `m` | Nearest multiple of `250000` to `n` |
| `d` | Distance `|n - m|`, always at most `125000` |
| `denom` | Product `k^(k - n - 1)` for `k` from `n + 2` to `m` |
| `R` | Montgomery radix `2^320` |

Every query computes `sf(n)` using the closer anchor with at most `125000` loop iterations.

For a small worked example, take `n = 3` and anchor `m = 5` (`d = 2`).
Then `sf(5) = 1! * 2! * 3! * 4! * 5! = 34560` and `5! = 120`.
The backward loop runs only `k = 5`, giving `acc = 5` and `denom = 5`.
Combining yields `sf(3) = 34560 * 5 / 120^2 = 172800 / 14400 = 12 = 1! * 2! * 3!`.

For `n = 6` and anchor `m = 3` (`d = 3`), the forward loop multiplies `k = 4, 5, 6`.
The steps give `(4!, 288)`, `(5!, 34560)`, and `(6!, 24883200)`.
The final result is `sf(6) = 24883200`.

Since `p` is prime and `n < p`, no factorial factor is divisible by `p`, so `(m!)^(-1) mod p` always exists.
Fermat's little theorem computes `(m!)^(-1) = (m!)^(p - 2) mod p` once per backward query.
Because `p` is `266` bits wide and `d <= 125000`, both modular exponentiations finish in under `300` squarings.

## Code

This block steps forward from `lowVal` to `highVal` while reducing `factWords` every second iteration.

```nim
static void factmulm_step_forward(factmulm_u64 *factWords, factmulm_u64 *prodWords, factmulm_u64 lowVal, factmulm_u64 highVal) {
  factmulm_u64 tempWords[5];
  factmulm_u64 stepCount = 0ULL;
  for (factmulm_u64 factorVal = lowVal; factorVal <= highVal; factorVal++) {
    factmulm_mul_small(factWords, factorVal);
    factmulm_mont_mul(prodWords, factWords, tempWords);
    factmulm_copy(tempWords, prodWords);
    stepCount++;
    if ((stepCount & 1ULL) == 0ULL) {
      factmulm_mont_mul(factWords, factmulm_mont_one, tempWords);
      factmulm_copy(tempWords, factWords);
    }
  }
}
```

- Closed loop bound: `highVal - lowVal + 1 <= 125000` steps.
- Trap avoided: `factWords` stays below `p * 10^16 < 2^319` because it reduces every two multiplications.
- Cost: `1.5` Montgomery multiplications and `1` small 5-word multiply per step.

This block builds `denomWords` in reverse order for backward steps from `highVal` down to `lowVal`.

```nim
static void factmulm_step_backward(factmulm_u64 *denomWords, factmulm_u64 lowVal, factmulm_u64 highVal) {
  factmulm_u64 accWords[5];
  factmulm_u64 tempWords[5];
  factmulm_copy(factmulm_mont_one, accWords);
  factmulm_copy(factmulm_mont_one, denomWords);
  factmulm_u64 stepCount = 0ULL;
  for (factmulm_u64 factorVal = highVal; factorVal >= lowVal; factorVal--) {
    factmulm_mul_small(accWords, factorVal);
    factmulm_mont_mul(denomWords, accWords, tempWords);
    factmulm_copy(tempWords, denomWords);
    stepCount++;
    if ((stepCount & 1ULL) == 0ULL) {
      factmulm_mont_mul(accWords, factmulm_mont_one, tempWords);
      factmulm_copy(tempWords, accWords);
    }
  }
}
```

- Closed loop bound: `highVal - lowVal + 1 = d - 1 <= 124998` steps.
- Trap avoided: `lowVal = targetN + 2 >= 3`, so the unsigned loop counter never underflows.
- Cost: same per-step cost as the forward loop.

This block decodes one `41`-character base-`89` number into five `64`-bit words without overflow.

```nim
proc decodeValue(rowIdx, startCol: int; outWords: var BigWords) =
  for wordIdx in 0 ..< wordCount:
    outWords[wordIdx] = 0'u64
  for charOffset in 0 ..< valueChars:
    let digitVal = digitMap[ord(checkpointRows[rowIdx][startCol + charOffset])]
    var carryVal = digitVal
    for wordIdx in 0 ..< wordCount:
      let curWord = outWords[wordIdx]
      let loPart = curWord and 0xffffffff'u64
      let hiPart = curWord shr 32
      let loProd = loPart * baseRadix + carryVal
      let hiProd = hiPart * baseRadix + (loProd shr 32)
      outWords[wordIdx] = (hiProd shl 32) or (loProd and 0xffffffff'u64)
      carryVal = hiProd shr 32
```

- Closed loop bound: `41 * 5 = 205` iterations per decoded number.
- Trap avoided: splitting each word into two `32`-bit halves prevents `64`-bit overflow during multiplication by `89`.
- Cost: constant time per query.

This block chooses the closer checkpoint and dispatches forward or backward stepping.

```nim
proc solveQuery(targetN: int): BigWords =
  let floorIdx = targetN div checkpointStep
  let remainder = targetN - floorIdx * checkpointStep
  var factMont: BigWords
  var prodMont: BigWords
  var ansMont: BigWords
  if remainder <= halfStep:
    loadCheckpoint(floorIdx, factMont, prodMont)
    if remainder > 0:
      let lowVal = uint64(floorIdx * checkpointStep + 1)
      stepForward(addr factMont[0], addr prodMont[0], lowVal, uint64(targetN))
    ansMont = prodMont
  else:
    let ceilIdx = floorIdx + 1
    let anchorN = ceilIdx * checkpointStep
    let dist = anchorN - targetN
    loadCheckpoint(ceilIdx, factMont, prodMont)
    var invFactMont: BigWords
    var invPowMont: BigWords
    var expDist: BigWords = [uint64(dist), 0'u64, 0'u64, 0'u64, 0'u64]
    modPow(addr factMont[0], addr modMinusTwoWords[0], addr invFactMont[0])
    modPow(addr invFactMont[0], addr expDist[0], addr invPowMont[0])
    var denomMont: BigWords
    if dist >= 2:
      stepBackward(addr denomMont[0], uint64(targetN + 2), uint64(anchorN))
    else:
      denomMont = montOneWords
    var tempMont: BigWords
    montMul(addr prodMont[0], addr denomMont[0], addr tempMont[0])
    montMul(addr tempMont[0], addr invPowMont[0], addr ansMont[0])
  montMul(addr ansMont[0], addr oneWords[0], addr result[0])
```

- Closed branch rule: `floorIdx` covers remainders `0..125000`, and `ceilIdx` covers `125001..249999`.
- Trap avoided: `targetN = 100000000` gives `remainder = 0`, so `ceilIdx` never exceeds `400`.
- Cost: one checkpoint decode plus at most `125000` steps and two short exponentiations.

## Complexity

This table lists time and space per phase for gap `S = 250000` and word count `W = 5`.

| Phase | Time | Space |
| --- | --- | --- |
| Input and output buffers | `O(T * log p)` | `O(1)` (`256 KiB` each) |
| Checkpoint decode | `O(T * valueChars * W)` | `O(1)` (`32.8 KB` static table) |
| Forward or backward walk | `O(T * (S / 2) * W^2)` | `O(W)` |
| Backward inverse and power | `O(T * (log p + log S) * W^2)` | `O(W)` |
| Total | `O(T * (S + log p) * W^2)` | `O(1)` extra memory |

A naive loop runs from `1` to `n` per query in `O(T * n * W^2)` time.
For `n = 10^8`, that requires `800` times more steps.
Checkpoint jumping keeps every query bounded by `S / 2 = 125000` steps and constant working memory.

# DIV2 — Divisors 2 (SPOJ)

<https://www.spoj.com/problems/DIV2/>

## Problem

Find every integer N from 1 to 1,000,000 whose divisor count exceeds 3 and whose
divisors all have divisor counts dividing d(N). Print every 108th such number.

Input: none. Output: one selected number per line.

| Item | Bound |
|---|---|
| Search range | 1 ≤ N ≤ 1,000,000 |
| Selection step | every 108th accepted number |
| Printed lines | 4,902 |
| Judge limit | 1 s, 1536 MB |

The step decides the output size; the range decides the sieve size.

The statement shows a shortened sample output:

```
267
511
753
...
999579
999781
999977
```

The judge expects all 4,902 lines; the first six are 267, 511, 753, 985, 1214, 1435.

Notation: `d(N)` is the divisor count, `k_i` is eᵢ + 1, `v_r(k)` is the power of
prime r inside k, and `floor(log_r k)` is the largest such power at most k.

## Idea

Mark each candidate by its prime factors, like crossing names off a list, then
print every 108th survivor. The condition collapses to "squarefree with at least
two prime factors". A sieve over multiples supplies that property.

The sieve costs one pass per multiple of each small prime, about N log log N marks.
Testing each N by listing all its divisors repeats work for every candidate.

| Step | Cost per item |
|---|---|
| Mark square multiples | one mark per multiple of p² |
| Count prime factors | one mark per multiple of p |
| Handle large residual prime | one comparison per N |

Squarefree survivors with two or more prime factors are the whole answer.

## Why It Works

1. Write N as the product of primes pᵢ with exponents eᵢ. Then d(N) is the product
   of kᵢ = eᵢ + 1.
2. Every divisor M chooses exponents fᵢ from 0 to eᵢ, so d(M) is the product of
   fᵢ + 1, and each factor ranges over 1 to kᵢ freely.
3. For a prime r, the biggest power of r at most kᵢ is r to the power
   floor(log_r kᵢ). Choosing fᵢ + 1 below that power lets d(M) carry more r
   factors than kᵢ does, unless that power divides kᵢ.
4. Hence kᵢ must equal its own largest power of r for every r. Only kᵢ = 1 or 2
   survives. Every exponent eᵢ is 0 or 1, so N is squarefree.
5. The rule d(N) > 3 then asks for at least two prime factors. Numbers with a
   prime factor above 1,000 keep that factor in `residual`.

| Term | Meaning |
|---|---|
| `k_i` | eᵢ + 1, the divisor-count factor of one prime |
| `d(N)` | product of all kᵢ |
| `v_r(k)` | exponent of r inside k |
| `floor(log_r k)` | largest v_r(g) for g ≤ k |
| `residual` | N after removing all prime factors at most 1,000 |

The table shows why the prime factors must be squarefree and at least two.

Script-traced selections from the generated output:

```
rank 108 -> 267 = 3 * 89,  d = 4, divisors 1 3 89 267
rank 216 -> 511 = 7 * 73,  d = 4, divisors 1 7 73 511
rank 324 -> 753 = 3 * 251, d = 4, divisors 1 3 251 753
```

Each printed line is a product of two distinct primes, so d(M) is 1, 2 or 4.

## Code

**Tables.** Square flags, factor counts, residuals and the small-prime sieve.

```nim
const maxValue = 1000000
const printStep = 108
const flushBlockBytes = 1 shl 18

var squareFree = newSeq[bool](maxValue + 1)
var primeFactorCount = newSeq[byte](maxValue + 1)
var residual = newSeq[int](maxValue + 1)
var composite = newSeq[bool](maxValue + 1)
for value in 1 .. maxValue:
  squareFree[value] = true
  residual[value] = value
```

The root limit is 1,000 because 1,000² is 1,000,000. One `residual` slot holds
the part of N left after small primes are removed.

**Multiples sweep.** Each prime below 1,001 marks its own multiples.

```nim
var rootLimit = 1000
for prime in 2 .. rootLimit:
  if not composite[prime]:
    var squareMultiple = prime * prime
    while squareMultiple <= maxValue:
      squareFree[squareMultiple] = false
      squareMultiple = squareMultiple + prime * prime
    var multiple = prime
    while multiple <= maxValue:
      primeFactorCount[multiple] = primeFactorCount[multiple] + 1
      var leftover = multiple
      while leftover mod prime == 0:
        leftover = leftover div prime
      residual[multiple] = leftover
      multiple = multiple + prime
    multiple = prime * prime
    while multiple <= maxValue:
      composite[multiple] = true
      multiple = multiple + prime
```

Square multiples advance by p², so 6 stays squarefree. A large residual prime
adds the last factor that the small-prime loop cannot see.

**Selection and output.** One scan of the range prints every 108th survivor.

```nim
var outputBuffer = ""
var acceptedCount = 0
for value in 2 .. maxValue:
  let factorNumber = int(primeFactorCount[value]) + int(residual[value] > 1)
  if squareFree[value] and factorNumber >= 2:
    acceptedCount = acceptedCount + 1
    if acceptedCount mod printStep == 0:
      outputBuffer.add $value
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
stdout.write outputBuffer
```

Only every 108th acceptance writes bytes. The final write emits the tail.

## Complexity

The sieve and the final scan each visit the whole range once.

| Phase | Time | Space |
|---|---|---|
| Table setup | O(N) | 3 arrays of N slots |
| Multiples sweep | O(N log log N) | same arrays |
| Selection scan | O(N) | output buffer |
| Output | one write per 256 KiB block | block buffer |

The sweep dominates, and output stays under 34 KiB.

| Measure | Big O |
|---|---|
| Time | O(N log log N) |
| Space | O(N) |

Listing divisors for every N costs far more than marking multiples once.

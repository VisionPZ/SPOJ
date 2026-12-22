# SHUFFLE1 — Shuffling (SPOJ)

<https://www.spoj.com/problems/SHUFFLE1/>

## Problem

A machine applies one fixed permutation P to a deck of N cards. Running it k times applies P^k. Given P and a wanted order Q, print the smallest k >= 0 with P^k = Q, or -1 when no k works.

Input holds several cases. Each case is three lines: the card count N, then P as N numbers, then Q as N numbers. A line holding N = 0 ends the input. Output is one line per case.

| Item | Bound |
|---|---|
| Cards N | 1 to 520 |
| Cases | until N = 0 |
| Answer | fits a 32-bit signed integer |
| Judge limit | 1 s, 1536 MB, 50000 B source |

Sample input:

```
4
2 3 4 1
3 4 1 2
4
2 3 4 1
1 3 2 4
10
2 1 3 5 6 7 8 9 10 4
1 2 3 9 10 4 5 6 7 8
0
```

Sample output:

```
2
-1
12
```

## Idea

Picture each card as a rider on a round track: one shuffle moves every rider one seat forward on its own track.

A shuffle is a permutation, so the cards split into disjoint cycles. On a cycle of length L, k shuffles move every card exactly k seats. The wanted order Q must be the same rotation r on that whole cycle, and then k must satisfy k = r (mod L).

The algorithm is cycle decomposition plus the Chinese Remainder Theorem (CRT: the rule for solving several clock equations at once). Each cycle costs O(L) to walk and O(log L) for one modular inverse. A brute force that simulates every power up to the permutation order can need billions of steps.

The takeaway: one congruence per cycle, then one CRT merge.

## Why It Works

1. P is a permutation, so its cycles are disjoint and every card returns to its seat after its cycle length.
2. P^k moves a card k seats along its cycle, so Q must rotate each cycle by a fixed offset r.
3. A cycle is consistent only when Q sends every node to the node at that same offset r. A mismatch means -1.
4. The answer must satisfy k = r (mod L) for every cycle, so it is a CRT problem.
5. Two equations k = r1 (mod m1) and k = r2 (mod m2) agree only when r1 = r2 (mod gcd(m1, m2)).
6. The CRT step keeps the smallest k for the merged modulus, which is the lcm of the lengths so far.
7. Once the merged modulus passes 2^31, the promised 32-bit answer is already fixed, so later cycles only need a congruence check.

| Term | Meaning |
|---|---|
| `cycleLength` | number of cards on the current loop |
| `rotation` | seats Q moves that loop, so k = rotation (mod cycleLength) |
| `modulusValue` | lcm of the loop lengths merged so far |
| `residueValue` | smallest k for the merged equations |
| `saturated` | modulus passed 2^31, so the answer can no longer grow |

A trace for one small deck:

```
N = 5, P = 2 1 4 5 3, Q = 2 1 5 3 4
cycle (1 2):   Q[1] = 2 sits at offset 1  ->  k = 1 (mod 2)
cycle (3 4 5): Q[3] = 5 sits at offset 2  ->  k = 2 (mod 3)
merge: k = 1 (mod 2) and k = 2 (mod 3)   ->  k = 5 (mod 6)
answer 5: P^5 = Q, and P^0 through P^4 are all different from Q
```

## Code

**Greatest common divisor.** The merge needs the shared factor of two moduli.

```nim
proc gcdValue(left, right: int): int =
  var first = left
  var second = right
  while second != 0:
    let remainder = first mod second
    first = second
    second = remainder
  first
```

The loop is Euclid's algorithm, so it ends in O(log min(left, right)) steps.

**Modular inverse.** The CRT step divides by a modulus, which means multiplying by its inverse.

```nim
proc modInverse(value, modulus: int): int =
  var oldRemainder = value
  var remainder = modulus
  var oldCoefficient = 1
  var coefficient = 0
  while remainder != 0:
    let quotient = oldRemainder div remainder
    let nextRemainder = oldRemainder - quotient * remainder
    oldRemainder = remainder
    remainder = nextRemainder
    let nextCoefficient = oldCoefficient - quotient * coefficient
    oldCoefficient = coefficient
    coefficient = nextCoefficient
  ((oldCoefficient mod modulus) + modulus) mod modulus
```

This is the extended Euclidean algorithm. The final adjustment keeps the result in 0 .. modulus-1.

**Input scan.** One buffer holds all of stdin, and a cursor walks it.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value
```

Skipping non-digits makes spaces, tabs, CR and blank lines equivalent. The scan touches each byte once.

**Cycle walk and rotation check.** Starting from an unvisited card, follow P until the loop closes.

```nim
    var cycleLength = 0
    var node = start
    while visitStamp[node] != generation:
      visitStamp[node] = generation
      cycleNodes[cycleLength] = node
      inc cycleLength
      node = shufflePerm[node]
    let firstTarget = wantedPerm[cycleNodes[0]]
    var rotation = -1
    for offset in 0..<cycleLength:
      if cycleNodes[offset] == firstTarget:
        rotation = offset
        break
    if rotation < 0:
      impossible = true
    else:
      for offset in 0..<cycleLength:
        if wantedPerm[cycleNodes[offset]] != cycleNodes[(offset + rotation) mod cycleLength]:
          impossible = true
          break
```

A generation stamp marks visited cards without clearing the array per case. The offset of Q at the first node fixes r, and the second loop proves Q is exactly that rotation.

**CRT merge.** Combine the new equation k = rotation (mod cycleLength) with the running one.

```nim
      let commonDivisor = gcdValue(modulusValue, cycleLength)
      var difference = (rotation - residueValue) mod commonDivisor
      if difference < 0:
        difference += commonDivisor
      if difference != 0:
        impossible = true
      else:
        let reducedLength = cycleLength div commonDivisor
        if reducedLength > 1:
          let reducedModulus = modulusValue div commonDivisor
          var rightSide = ((rotation - residueValue) div commonDivisor) mod reducedLength
          if rightSide < 0:
            rightSide += reducedLength
          let inverse = modInverse(reducedModulus mod reducedLength, reducedLength)
          let step = (rightSide * inverse) mod reducedLength
          residueValue = residueValue + modulusValue * step
        modulusValue = modulusValue * reducedLength
        if modulusValue > answerLimit:
          saturated = true
```

The new modulus is the lcm, which is `modulusValue / g * cycleLength`. The residue shifts by whole copies of the old modulus, so it stays the smallest solution.

**Saturated check.** Past 2^31 the residue is the final answer, so only consistency remains.

```nim
      if residueValue mod cycleLength != rotation mod cycleLength:
        impossible = true
```

The promised answer fits 32 bits, so a later cycle either agrees with the fixed residue or no valid answer exists.

**Output.** One line per case, buffered.

```nim
  if impossible:
    outputBuffer.add "-1\n"
  else:
    outputBuffer.add $residueValue
    outputBuffer.add '\n'
```

The buffer holds one line per case and is written once at the end.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Cycle walk and checks | O(N) per case | O(N) |
| CRT merge | O(N log N) worst | O(1) extra |
| Output | O(answer lines) | O(answer lines) |

| Measure | Big O |
|---|---|
| Time | O(total cards * log 520) |
| Space | O(520) |

The table shows every case is linear up to a tiny log factor. Simulating all powers instead costs O(order * N), and the order can pass 2^31.

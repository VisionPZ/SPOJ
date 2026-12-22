# FALTAENV — Falta Envido (SPOJ)

<https://www.spoj.com/problems/FALTAENV/>

## Problem

A Spanish deck holds four suits with ten cards each, numbered 1-7 and 10-12. A card's envido value is its number, except 10, 11 and 12, which count 0. A three-card hand scores either one card's value or 20 plus the values of two same-suit cards, whichever is higher. Given a hand, find the largest score increase from swapping exactly one card for a different deck card.

Input is a sequence of cases, six tokens per line: `N1 S1 N2 S2 N3 S3`. The final line `-1 * -1 * -1 *` ends the input. Output one integer per case.

| Item | Bound |
|---|---|
| Cards per suit | 10 |
| Cards in a hand | 3 |
| Card numbers | 1-7, 10-12 |
| Suits | espada, basto, copa, oro |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
12 espada 10 basto 11 basto
7 espada 1 oro 2 oro
7 espada 1 oro 6 espada
-1 * -1 * -1 *
```

The sample output:

```
7
10
0
```

## Idea

The aha moment: a hand holds only three cards, so the answer comes from trying every legal swap instead of reasoning about which card helps. It is like checking every key on a small keyring rather than guessing which one fits.

The algorithm is exhaustive search with a constant-time hand score. For each of the 3 cards to drop and each of the 40 deck cards, build the new hand and score it. That is 120 candidate hands per case, each scored with a few comparisons. The naive alternative scans every possible three-card hand from the deck, about 9880 per case, and most of those hands are not reachable by one swap.

Takeaway: when the search space is 120 hands, brute force is the exact and fastest plan.

## Why It Works

1. The envido value of a card is its number for 1-7 and 0 for 10-12.
2. A hand's score is the best of the three single values and the three same-suit pairs, so every legal choice is covered.
3. A legal swap drops one of the three cards and adds one deck card that is not already in the hand.
4. Enumerating all `3 x 40` swaps visits every legal resulting hand exactly once.
5. Keeping the best gain at 0 is safe: replacing a card outside the best score never lowers it, so the true maximum is at least 0.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `envidoValue` | the card value: the number for 1-7, else 0 |
| `singleValue` | score from one card |
| `pairValue` | `20 +` the two same-suit values |
| `originalScore` | best score of the given hand |
| `bestGain` | largest score rise over all swaps |

The table names each quantity used by the search.

A trace for the hand `7 espada 1 oro 2 oro`, whose original score is 23:

| Drop | Best card to add | New score | Gain |
|---|---|---|---|
| 7 espada | 7 oro | 29 | 6 |
| 1 oro | 6 espada | 33 | 10 |
| 2 oro | 6 espada | 33 | 10 |

The best row gives answer 10, which matches the second sample line.

## Code

**Input buffer and scanners.** The whole stream is read once, then walked by index.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

```nim
proc nextWord(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos
```

The number scanner handles the `-1` sentinel, and the word scanner returns suit names. Both cost one pass over the bytes they consume.

**Envido score.** Singles and same-suit pairs are compared in one place.

```nim
proc envidoValue(number: int): int =
  if number >= 10: 0 else: number

proc handScore(numbers: array[3, int], suits: array[3, string]): int =
  result = 0
  for index in 0..2:
    let singleValue = envidoValue(numbers[index])
    if singleValue > result:
      result = singleValue
  for first in 0..2:
    for second in (first + 1)..2:
      if suits[first] == suits[second]:
        let pairValue = 20 + envidoValue(numbers[first]) + envidoValue(numbers[second])
        if pairValue > result:
          result = pairValue
```

Three cards give three singles and three pairs, so six checks cover the full rule.

**Swap search.** Each discard is paired with every deck card that is not already in the hand.

```nim
    for deckNumber in deckNumbers:
      for deckSuit in deckSuits:
        var inHand = false
        for cardIndex in 0..2:
          if numbers[cardIndex] == deckNumber and suits[cardIndex] == deckSuit:
            inHand = true
        if inHand:
          continue
```

```nim
        let gain = handScore(newNumbers, newSuits) - originalScore
        if gain > bestGain:
          bestGain = gain
```

The duplicate check keeps the new hand legal, and the gain comparison keeps the largest rise.

**Output.** Answers collect in one buffer, flushed in blocks.

```nim
  outputBuffer.add $bestGain
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One write per 64 KiB block keeps the stream layer out of the per-case path.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Score one hand | `O(1)` | `O(1)` |
| Swap search | `3 x 40 x O(1)` per case | `O(1)` |
| Output | `O(output bytes)` | `O(block)` |

| Measure | Big O |
|---|---|
| Time | `O(input bytes + output bytes)` |
| Space | `O(input bytes)` |

Full deck enumeration would cost `O(C(40, 3))` hands per case, which is why the one-swap search wins.

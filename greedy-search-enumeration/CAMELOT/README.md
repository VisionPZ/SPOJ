# CAMELOT — Camelot (SPOJ)

<https://www.spoj.com/problems/CAMELOT/>

## Problem

A 52-card deck is dealt in a fixed order onto a 4x4 board of 16 slots. You choose where each card sits and which cards to take off. The question is whether some sequence of choices clears every card except the Jacks, Queens and Kings.

Jacks may sit only in the middle two slots of the first and last columns. Queens may sit only in the middle two slots of the first and last rows. Kings may sit only in the corners. Every other card may sit in any empty slot. A card or a pair of cards may be taken off when the values add to 10. An Ace is worth 1 and a 10 is taken alone. Jacks, Queens and Kings are never taken off. Taking cards off is allowed only when the board is full or the deck is empty. A full board that offers no pair loses the game.

Input is one line per test case. Each line is a 52-character deck string, the first card dealt first. A `10` is written `0`. The last line is a single `*`. Output is one line per case: `Y` when the game can be won, `N` otherwise.

| Item | Bound |
|---|---|
| Test cases | any number of lines until `*` |
| Deck | exactly 52 cards, 4 of each face value |
| Board | 16 slots |
| Judge limit | 1 s, 1536 MB, source 50000 B |

The unbounded case count drives the design: each deck must be decided in one cheap pass.

```
AAAA222233334444555566667777888899990000JJJJQQQQKKKK
JJJJQQQQKKKKA9A9A9A928282828373737374646464655550000
JJJJQQQQKKKKA9A9A9A928282828333377774646464655550000
28333377774646464655550000JJJJQQQQKKKKA9A9A9A9282828
*
```

```
N
Y
N
Y
```

## Idea

Think of the board as a shelf with limited space, where a helper keeps arriving to take away matched items.

The aha moment: Jacks, Queens and Kings never leave, so each one dealt permanently shrinks the space left for the plain cards. Everything else is a buffer of plain cards waiting to be matched into pairs that add to 10. This is a single greedy simulation over a small counter array, costing one step per card, so O(52) work per deck. A search over every placement and every removal is far slower and, as it turns out, unnecessary.

Takeaway: track how full the board is and the unmatched values; that is the whole game.

## Why It Works

1. A Jack, Queen or King is never taken off. Each one dealt reduces the board space for plain cards by one. At any moment at most `16 - jqk` plain cards fit, where `jqk` counts the Jacks, Queens and Kings dealt so far.
2. Taking off a matched pair removes one card of a value and one of its complement, or two fives, or a single 10. This frees slots and leaves the unmatched counts unchanged, so it never hurts later matching. Taking every available pair whenever the board is full is always safe.
3. Slots of one kind are interchangeable, and a plain card may sit in any empty slot. Seating therefore never decides whether the next Jack, Queen or King fits; only how full the board is decides it.
4. So the game reduces to one pass: keep counts of plain values, and when the board is full remove all pairs. The game is lost exactly when the board is full and no pair remains.

The simulation carries these terms:

| Term | Meaning |
|---|---|
| `jqk` | Jacks, Queens and Kings dealt so far |
| `capacity` | free space for plain cards, `16 - jqk` |
| `bufferSize` | plain cards on the board |
| `counts[v]` | copies of value `v` on the board |
| pair | values `v` and `10 - v`, or two fives, or a lone 10 |

At every step `bufferSize <= capacity`, and a removal sets `bufferSize` to the number of unmatched cards.

A trace on the third sample deck, generated from the same rules:

```
  cap  4  3x3             place 3      ->  3x4
  cap  4  3x4             remove pairs ->  3x4
  cap  4  3x4             still full, no pair -> LOST
```

Four 3s fill the board, no 7 is present, so nothing can be taken off and the case answers `N`, matching the sample.

## Code

Read all input once, then scan it.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

The loop runs once per line and appends a newline, so the last line is terminated too. One buffer holds the whole stream, so the scan below never touches the file again.

Cancel every pair, leaving only unmatched values.

```nim
proc reducePairs() =
  for v in 1..5:
    let w = 10 - v
    if v == w:
      counts[v] = counts[v] mod 2
    else:
      let mn = min(counts[v], counts[w])
      counts[v] -= mn
      counts[w] -= mn
  counts[10] = 0
  bufferSize = 0
  for v in 1..10:
    bufferSize += counts[v]
```

The loop runs over the five pair values only. A five cancels in twos, a 10 is always taken, and the final sum refreshes `bufferSize`.

The core pass. A full board triggers a removal before the next card is placed.

```nim
  for i in 0..<deck.len:
    let card = cardValue(deck[i])
    let capacity = boardSlots - jqk
    if bufferSize >= capacity:
      reducePairs()
      if bufferSize >= capacity:
        return false
    if card >= 11:
      jqk += 1
    else:
      counts[card] += 1
      bufferSize += 1
  reducePairs()
  bufferSize == 0
```

The removal runs when `bufferSize` reaches `capacity`, that is, when all 16 slots are full. A second full check catches the board that stays full after removal, which is the only losing case. The final call handles an empty deck.

Split the stream on newlines and ignore spacing.

```nim
  elif ch == '\n':
    if deck.len > 0:
      appendOutput(if solve(deck): 'Y' else: 'N')
      appendOutput('\n')
      deck = ""
  elif isCardChar(ch):
    deck.add ch
```

A newline closes one deck and prints one answer, and a `*` stops the scan. Spaces, tabs and carriage returns are dropped, so the byte shape of the input does not matter. Output collects in one buffer and flushes in blocks.

## Complexity

One pass per deck over a fixed 16-slot board and a fixed 10-entry counter array.

| Phase | Time | Space |
|---|---|---|
| Read input | one pass over input bytes | input bytes |
| Decide a deck | one step per card | fixed counters |
| Output | one buffered write | output buffer |

Every phase is linear in the input, and the decision work is constant per card. The overall bounds:

| Measure | Big O |
|---|---|
| Time | O(total input bytes) |
| Space | O(input bytes) for the stored input, O(1) working memory |

A search over every placement and removal would be exponential in the deck length. The simulation settles each deck in linear time.

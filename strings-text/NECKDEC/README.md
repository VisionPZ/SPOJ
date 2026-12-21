# NECKDEC — Necklace Decomposition (SPOJ)

<https://www.spoj.com/problems/NECKDEC/>

## Problem

A necklace is a binary string that is the lexicographically smallest of its cyclic rotations. Every string S splits uniquely into necklaces `S = T1 T2 ... Tk` with `Ti+1 < Ti` and `Ti Ti+1` not a necklace. Print that decomposition as `(T1)(T2)...(Tk)`.

Input starts with the number of scenarios, then one binary string per scenario, each at most 100 characters. Output is one decomposition line per scenario.

| Item | Bound |
|---|---|
| Scenarios n | positive, until end of input |
| String length | 1 to 100 |
| Alphabet | 0 and 1 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
5
0
0101
0001
0010
11101111011
```

The sample output:

```
(0)
(0101)
(0001)
(001)(0)
(111)(01111)(011)
```

## Idea

A necklace is a power of a Lyndon word (a string strictly smaller than all its proper suffixes). The Chen-Fox-Lyndon factorization splits any string into non-increasing Lyndon words, and it is unique. Grouping equal neighbors of that factorization gives exactly the required necklaces.

The aha moment: the decomposition is not something to search for. Compute the Lyndon factorization with Duval's algorithm, then glue equal adjacent factors. The strict decrease between groups is automatic, and a concatenation of two different Lyndon powers cannot be a necklace.

Duval's algorithm compares characters with a sliding match pointer and emits each factor once. It costs `O(length)` time with no extra memory beyond the factors. Enumerating every split and testing the necklace condition costs `O(2^length * length^2)`, which is hopeless past a dozen characters.

The takeaway: a unique decomposition with an ordering condition is usually the Lyndon factorization in disguise.

## Why It Works

1. Every necklace is `w^a` for one Lyndon word w, because the smallest rotation of a string generates a primitive word repeated.
2. The Chen-Fox-Lyndon factorization is the unique split into Lyndon words `l1 >= l2 >= ... >= lm`.
3. Two adjacent groups in the required decomposition must be different Lyndon powers with `w^a > v^b`, which is exactly a maximal run of equal factors.
4. A run `w^a` is a necklace, since `w` is Lyndon and a power of the minimal rotation is minimal.
5. If `w^a v^b` were a necklace with `w > v`, its unique Lyndon factorization would have a single generator, forcing `w = v`, a contradiction.
6. Duval's algorithm produces the Chen-Fox-Lyndon factorization in linear time.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `text` | one binary string |
| `match` | start of the current period being compared |
| `finish` | scan position |
| `factorLength` | `finish - match`, the Lyndon word length |
| `factors` | the Chen-Fox-Lyndon list |
| `grouped` | necklaces after gluing equal neighbors |

The table names the quantities in the scan.

A script trace for two sample strings follows:

```
string 0010
  Lyndon factors: ['001', '0']
  grouped necklaces: ['001', '0']
  output: (001)(0)
string 11101111011
  Lyndon factors: ['1', '1', '1', '01111', '011']
  grouped necklaces: ['111', '01111', '011']
  output: (111)(01111)(011)
```

In the second string, three `1` factors glue into one necklace.

## Code

**String scan.** A binary string is a run of digits.

```nim
proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    result.add inputData[scanPos]
    inc scanPos
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all work. It costs one pass over the string.

**Duval factorization.** The scan emits Lyndon words in non-increasing order.

```nim
  var start = 0
  while start < textLength:
    var finish = start + 1
    var match = start
    while finish < textLength and text[match] <= text[finish]:
      if text[match] < text[finish]:
        match = start
      else:
        inc match
      inc finish
    let factorLength = finish - match
    while start <= match:
      factors.add text[start..<start + factorLength]
      start += factorLength
```

A larger character restarts the period at `start`, an equal one extends it, and a smaller one ends the run. Each factor is emitted once, so the loop is linear.

**Grouping.** Equal neighbors concatenate into one necklace.

```nim
  var grouped: seq[string] = @[]
  var lastFactor = ""
  for factor in factors:
    if grouped.len > 0 and lastFactor == factor:
      grouped[^1] = grouped[^1] & factor
    else:
      grouped.add factor
    lastFactor = factor
```

Comparing against `lastFactor` rather than the glued group keeps runs of equal factors together. The glued group is a power of one Lyndon word.

**Output.** Parentheses around each necklace, one line per scenario.

```nim
  for necklace in grouped:
    outputBuffer.add '('
    outputBuffer.add necklace
    outputBuffer.add ')'
  outputBuffer.add '\n'
stdout.write outputBuffer
```

The buffer holds at most a few kilobytes per scenario, and one write flushes it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Duval | `O(length)` | `O(length)` |
| Grouping | `O(length)` | `O(length)` |
| Output | `O(length)` | `O(length)` |

The table shows every phase is linear in the string.

| Measure | Big O |
|---|---|
| Time | `O(total characters)` |
| Space | `O(longest string)` |

Trying every split and testing the necklace condition is `O(2^length * length^2)`, which is why the linear factorization matters.

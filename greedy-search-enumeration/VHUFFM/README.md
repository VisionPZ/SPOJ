# VHUFFM — Variable Radix Huffman Encoding (SPOJ)

<https://www.spoj.com/problems/VHUFFM/>

## Problem

Build an optimal prefix code for the first `N` uppercase letters using their frequencies.
The code symbols are the first `R` decimal digits. Print every code and the average code length.

Input: one data set per line with the radix, the letter count, then one frequency per letter. A line whose first number is zero ends the input. Output: a set number and a two-decimal average, then an indented letter and its code per letter, then a blank line.

| Item | Bound |
|---|---|
| Radix `R` | 2 to 10 |
| Letter count `N` | 2 to 26 |
| Frequency `fi` | 1 to 999 |
| Judge limit | 1 s, 1536 MB |

The sample in and out:

```
2 5 5 10 20 25 40
2 5 4 2 2 1 1
3 7 20 5 8 5 12 6 9
4 6 10 23 18 25 9 12
0
```

```
Set 1; average length 2.10
    A: 1100
    B: 1101
    C: 111
    D: 10
    E: 0

Set 2; average length 2.20
    A: 11
    B: 00
    C: 01
    D: 100
    E: 101

Set 3; average length 1.69
    A: 1
    B: 00
    C: 20
    D: 01
    E: 22
    F: 02
    G: 21

Set 4; average length 1.32
    A: 32
    B: 1
    C: 0
    D: 2
    E: 31
    F: 33

```

## Idea

Repeatedly merge the lowest-frequency letters, like sorting a hand of cards by value and pairing the smallest ones first. The program stores each merge as a tree node holding the member letters and the smallest original letter index for tie-breaking. It sorts the remaining nodes by frequency then earliest index, merges `R` at a time, and assigns digits `0` through `R-1` in that order. Each code digit is appended when a letter's group is merged, then printed in reverse. Fictitious zero-frequency letters pad the count to `k*(R-1)+R`, so every merge is full. Sorting costs `O(R^2 log R)` per merge with at most 26 letters, far below the naive search over all groupings.

## Why It Works

1. A merge tree is a prefix code: no letter's digit string prefixes another, because they diverge at their last shared merge.
2. Huffman's greedy merge of the lowest frequencies gives the minimum weighted path length for any radix.
3. Ties break by earliest original letter, matching the statement's rule for both frequency ties and digit assignment.
4. Padding with fictitious letters after all real letters keeps them last in every comparison and omits them from output.

| Term | Meaning |
|---|---|
| `paddedCount` | letter count raised so `(paddedCount-1) mod (R-1) = 0` |
| `earliestIndex` | smallest original letter index in a group, used for ties |
| `memberIndices` | original letters inside a group, one code digit added per merge |
| `weightedLength` | sum of frequency times code length |
| `totalFrequency` | sum of all real frequencies |

The table fixes the merge count and the cost formula.

Set 1 from the sample, with radix 2:

```
frequencies: A=5 B=10 C=20 D=25 E=40   total=100
merge 1: A(5),B(10) -> 15        codes A+B get 0,1
merge 2: group(15),C(20) -> 35   group gets 0, C gets 1
merge 3: group(35),E(40) -> 75   group gets 0, E gets 1
merge 4: group(75),D(25) -> 100  group gets 0, D gets 1
A=1100  B=1101  C=111  D=10  E=0
weighted = 5*4+10*4+20*3+25*2+40*1 = 210  average = 2.10
```

The trace matches the sample output and shows why digits print in reverse merge order.

## Code

`firstDigitValue` maps an index to a digit byte. `flushBlockBytes` sets the 256 KiB output block.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
```

Both values are constants, so no per-case setup is needed.

**Input reader.** Digits are scanned from one buffer by index.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value
```

The scan position survives between calls as a `var` parameter. No substring or parse call allocates.

**Tie order.** Frequency comes first, then the earliest original letter.

```nim
proc precedes(leftNode, rightNode: HuffNode): bool =
  if leftNode.frequency != rightNode.frequency:
    return leftNode.frequency < rightNode.frequency
  return leftNode.earliestIndex < rightNode.earliestIndex
```

This single comparator implements both tie rules from the statement.

**Node sort.** Insertion sort keeps the smallest nodes at the front.

```nim
proc sortNodes(nodeList: var seq[HuffNode]) =
  for rightPos in 1 .. nodeList.len - 1:
    var cursor = rightPos
    while cursor > 0 and not precedes(nodeList[cursor - 1], nodeList[cursor]):
      swap nodeList[cursor - 1], nodeList[cursor]
      cursor -= 1
```

At most 36 nodes exist, so insertion sort beats a heap's overhead here.

**Encoder.** One pass of merges builds all codes.

```nim
proc encodeSet(radix, symbolCount: int, frequencies: seq[int]): seq[seq[int]] =
  var nodeList: seq[HuffNode]
  for symbolPos in 0 .. symbolCount - 1:
    var members: seq[int]
    members.add symbolPos
    nodeList.add HuffNode(frequency: frequencies[symbolPos], earliestIndex: symbolPos, memberIndices: members)
  var paddedCount = symbolCount
  while (paddedCount - 1) mod (radix - 1) != 0:
    var members: seq[int]
    nodeList.add HuffNode(frequency: 0, earliestIndex: paddedCount, memberIndices: members)
    paddedCount += 1
  var codeDigits: seq[seq[int]]
  for symbolPos in 0 .. symbolCount - 1:
    codeDigits.add newSeq[int]()
  while nodeList.len > 1:
    sortNodes(nodeList)
    var combinedFrequency = 0
    var combinedEarliest = nodeList[0].earliestIndex
    var combinedMembers: seq[int]
    for digit in 0 .. radix - 1:
      for member in nodeList[digit].memberIndices:
        codeDigits[member].add digit
        combinedMembers.add member
      combinedFrequency += nodeList[digit].frequency
      if nodeList[digit].earliestIndex < combinedEarliest:
        combinedEarliest = nodeList[digit].earliestIndex
    var combinedNode = HuffNode(frequency: combinedFrequency, earliestIndex: combinedEarliest, memberIndices: combinedMembers)
    var nextList: seq[HuffNode]
    for nodePos in radix .. nodeList.len - 1:
      nextList.add nodeList[nodePos]
    nextList.add combinedNode
    nodeList = nextList
  return codeDigits
```

Fictitious nodes get indices at or beyond `symbolCount`, so they sort last. Each merge appends one digit to every member letter.

**Driver.** One read of all input, one buffered write of all output.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
var caseNumber = 0
var radix = nextInt(inputData, scanPos)
while radix != 0:
  let symbolCount = nextInt(inputData, scanPos)
  var frequencies: seq[int]
  for symbolPos in 0 .. symbolCount - 1:
    frequencies.add nextInt(inputData, scanPos)
  caseNumber += 1
  let codeDigits = encodeSet(radix, symbolCount, frequencies)
  var weightedLength = 0.int64
  var totalFrequency = 0.int64
  for symbolPos in 0 .. symbolCount - 1:
    weightedLength += int64(frequencies[symbolPos]) * int64(codeDigits[symbolPos].len)
    totalFrequency += int64(frequencies[symbolPos])
  let average = formatFloat(float64(weightedLength) / float64(totalFrequency), ffDecimal, 2)
  outputBuffer.add "Set "
  outputBuffer.add $caseNumber
  outputBuffer.add "; average length "
  outputBuffer.add average
  outputBuffer.add '\n'
  for symbolPos in 0 .. symbolCount - 1:
    outputBuffer.add "    "
    outputBuffer.add char(ord('A') + symbolPos)
    outputBuffer.add ": "
    for digitPos in countdown(codeDigits[symbolPos].len - 1, 0):
      outputBuffer.add char(firstDigitValue + codeDigits[symbolPos][digitPos])
    outputBuffer.add '\n'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  radix = nextInt(inputData, scanPos)

stdout.write outputBuffer
```

`formatFloat` with `ffDecimal` and precision 2 rounds the average. The `countdown` loop prints digits in reverse merge order, as the statement requires.

## Complexity

The letter count is tiny, so sorting dominates the merge loop.

| Phase | Time | Space |
|---|---|---|
| Input read | one digit pass over the buffer | input bytes |
| One merge | sort at most 36 nodes, then `R` member visits | one node and digit list |
| One case | about `N/(R-1)` merges | `N` code lists |
| Output | one write per 256 KiB block | block buffer |

The table shows that a case costs a few hundred operations.

| Measure | Big O |
|---|---|
| Time | `O(N log N)` per case with at most 26 letters |
| Space | `O(N)` for codes and nodes |

A naive search over all groupings grows exponentially in `N`; the greedy merges finish in microseconds.

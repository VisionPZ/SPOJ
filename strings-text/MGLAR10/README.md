# MGLAR10 — Growing Strings (SPOJ)

<https://www.spoj.com/problems/MGLAR10/>

## Problem

A string can grow into another by gaining letters at either end, so the shorter one always appears as a consecutive block inside the longer one. For each test case, report the length of the longest sequence of distinct strings where every string is a substring of the next.

Input holds several test cases. Each starts with the count N, followed by N distinct non-empty lowercase strings. A final line with 0 ends the file. Output one integer per test case.

| Item | Bound |
|---|---|
| Test cases | several, ended by a single 0 |
| Strings per test case | 1 to 10^4 |
| String length | 1 to 1000 |
| Sum of lengths per test case | at most 10^6 |
| Alphabet | 26 lowercase letters |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The per-test-case sum of lengths drives the design: one automaton pass over a million letters must stay linear.

The sample input:

```
6
plant
ant
cant
decant
deca
an
2
supercalifragilisticexpialidocious
rag
0
```

The sample output:

```
4
2
```

## Idea

Picture a family tree of strings, where a string is a child of every string it contains as a block. The answer is the height of the tallest family line, and the tree is never drawn. The trick is to load all strings into one Aho-Corasick automaton, a machine that matches a whole dictionary at once while scanning text. Each trie node keeps two numbers: the best line ending in any substring of its path, and the best line ending in any suffix of its path. The suffix number travels along failure links, so one breadth-first pass fills every node in `O(total length)` time.

The naive way compares every pair of strings with a substring search, which costs `O(N^2 * length)` and collapses at ten thousand strings.

The takeaway: the longest chain over a substring order is a dynamic program on the fail links of one automaton.

## Why It Works

1. A sequence is valid exactly when each string is a proper substring of the next, so the answer is the longest chain in the substring order.
2. For a trie node with path text P, every proper substring of P is either a substring of the parent path or a suffix of P.
3. Suffixes of P are exactly the nodes on the failure chain, so failure links carry all suffix information.
4. `bestHere[node] = max(bestHere[parent], chainBest[node])` records the best chain among all substrings of the path.
5. `chainBest[node] = max(chainBest[fail], endHere)` and a terminal node sets `endHere = 1 + max(bestHere[parent], chainBest[fail])`.
6. Breadth-first order visits every node after its parent and after its fail link, so each value is final when read.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `transitions` | dense 26-way automaton table |
| `failure` | node of the longest proper suffix that is a trie node |
| `terminal` | true when a full input string ends at the node |
| `bestHere` | best chain among all substrings of the path |
| `chainBest` | best chain among suffixes of the path |
| `endHere` | chain ending exactly at this node, when terminal |

The table names each array by the question it answers.

A script trace on the sample set:

```
an      -> 1
ant     -> 2  (extends an)
cant    -> 3  (extends ant)
deca    -> 1
plant   -> 3  (extends ant)
decant  -> 4  (extends cant)
answer: 4
```

The chain `an -> ant -> cant -> decant` reaches 4, matching the sample answer, while `deca -> decant` stays short.

## Code

**Input and scanners.** The whole stream lands in one buffer, then digits and words are read by index.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

```nim
proc readInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanners skip any separator, so spaces, tabs, CRLF and blank lines all parse. Each costs one pass over its token.

**Trie insertion.** Every string is stored once, and the node of its last letter is marked terminal.

```nim
  for index in 0..<wordCount:
    var node = 0
    for offset in 0..<wordLength[index]:
      let letter = int(inputData[wordStart[index] + offset]) - 97
      let slot = node * 26 + letter
      let child = transitions[slot]
      if child == 0:
        transitions[slot] = int32(nodeCount)
        parentNode[nodeCount] = int32(node)
        node = nodeCount
        inc nodeCount
      else:
        node = int(child)
    terminal[node] = true
```

Shared prefixes reuse nodes, so the node count never exceeds the total length plus one.

**Breadth-first dynamic program.** Each node inherits the best chain of its fail link and extends it when terminal.

```nim
  while head < tail:
    let node = int(queue[head])
    inc head
    let failNode = int(failure[node])
    var endHere = 0
    if terminal[node]:
      var base = int(bestHere[int(parentNode[node])])
      if int(chainBest[failNode]) > base:
        base = int(chainBest[failNode])
      endHere = base + 1
    var inherited = int(chainBest[failNode])
    if endHere > inherited:
      inherited = endHere
    chainBest[node] = int32(inherited)
    var bestValue = int(bestHere[int(parentNode[node])])
    if inherited > bestValue:
      bestValue = inherited
    bestHere[node] = int32(bestValue)
    if inherited > answer:
      answer = inherited
```

**Automaton completion.** Missing edges are redirected to the fail node's edge, which makes later lookups constant time.

```nim
    for letter in 0..25:
      let slot = node * 26 + letter
      let child = transitions[slot]
      if child != 0:
        failure[int(child)] = transitions[failNode * 26 + letter]
        queue[tail] = child
        inc tail
      else:
        transitions[slot] = transitions[failNode * 26 + letter]
```

Every node is enqueued once, so the loop runs in `O(nodes * 26)`.

**Output.** One integer per test case collected in a buffer and written once.

```nim
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
```

The answer never exceeds 1001, since a chain needs strictly increasing lengths inside a 1000-letter string.

## Complexity

One lead-in: the phases below are all linear in the input size.

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Trie build | `O(total length)` | `O(total length * 26)` |
| Breadth-first pass | `O(nodes * 26)` | `O(nodes)` |
| Output | `O(test cases)` | `O(test cases)` |

The dense table trades memory for constant-time transitions, and 1536 MB allows it.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(total input length)` |
| Space | `O(largest test case length)` |

The pairwise substring comparison is `O(N^2 * length)`, which is why the automaton pass matters.

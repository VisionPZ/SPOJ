# CARDFLIP — Dolan and Nephews (SPOJ)

<https://www.spoj.com/problems/CARDFLIP/>

## Problem

A stack holds cards numbered 1 through n from top to bottom. nephews reverse a consecutive block of positions or ask which card sits at a position or where a given card sits. Answer every question after all earlier reversals.

The first line holds n and q. Each of the next q lines holds an operation number, then one or two positions. Operation 1 takes i and j and reverses that position range. Operation 2 takes a position and asks for its card. Operation 3 takes a card and asks for its position.

Output one line per question.

| item | bound |
|---|---|
| cards n | 1 to 100000 |
| operations q | 1 to 100000 |
| judge limit | 500 ms, 1536 MB |

Positions and card labels both stay within 1 through n.

Sample input:

```
10 5
1 2 6
2 5
1 4 9
3 4
2 4
```

Sample output:

```
3
9
9
```

## Idea

Picture the deck as a row of beads on a string, where cutting and rejoining segments is cheaper than sliding every bead. An implicit treap stores the deck in position order without storing positions. Each node keeps its subtree size, so splitting and merging move whole segments in logarithmic time. A naive list reversal touches every card in the range, while the treap reverses a block by swapping two child pointers. Position queries walk down by subtree size, and card queries walk up through parent links. Each operation costs logarithmic time, so the long input stays manageable.

## Why It Works

1. An implicit treap orders nodes by their position in the sequence, not by a stored key.
2. Splitting after k nodes separates the first k cards from the rest.
3. Reversing a middle treap swaps its children and marks a pending flag.
4. Pushing that flag reverses the children, so every descendant stays correct.
5. A node index equals its card number, so a card query starts at a known node.

| term | meaning |
|---|---|
| `subtreeSize` | number of cards in a node subtree |
| `reverseFlag` | marks children already swapped but not yet pushed down |
| `mergeTrees` | joins two treaps whose cards are in sequence order |
| `splitTree` | cuts a treap after a given number of positions |
| `rankOfNode` | position of a card, using parent links and pending flags |

The flag rule keeps reversal lazy without changing subtree sizes.

A script trace over the sample operations gives these decks and answers:

```
operation        deck after operation                     question
1 2 6            1 6 5 4 3 2 7 8 9 10                   -
2 5              1 6 5 4 3 2 7 8 9 10                   3
1 4 9            1 6 5 9 8 7 2 3 4 10                   -
3 4              1 6 5 9 8 7 2 3 4 10                   9
2 4              1 6 5 9 8 7 2 3 4 10                   9
```

The three answers match the sample output exactly.

A card query must flip its rank when an ancestor has a pending flag, since that ancestor reverses the segment containing the card.

## Code

**Input and packed node array.** The bulk reader loads stdin, and all fields for one treap node live in a single 24-byte struct.

```nim
const flushBlockBytes = 1 shl 17
const maxCards = 100005

type TreapNode = object
  left: int32
  right: int32
  parent: int32
  size: int32
  priority: uint32
  rev: uint8

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

var scanPos = 0

proc nextInt(data: string, pos: var int): int32 {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int32 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int32(ord(data[pos]) - 48)
    pos += 1
  return value

var outBuf: array[0 .. flushBlockBytes + 32, char]
var outLen = 0

proc flushOut() {.inline.} =
  if outLen > 0:
    discard writeBuffer(stdout, addr outBuf[0], outLen)
    outLen = 0

proc writeIntLine(v: int32) {.inline.} =
  var digits: array[0 .. 11, char]
  var n = v
  var k = 0
  if n == 0:
    digits[0] = '0'
    k = 1
  else:
    while n > 0:
      digits[k] = char(48 + (n mod 10))
      n = n div 10
      k += 1
  while k > 0:
    k -= 1
    outBuf[outLen] = digits[k]
    outLen += 1
  outBuf[outLen] = '\n'
  outLen += 1
  if outLen >= flushBlockBytes:
    flushOut()

var nodes: array[0 .. maxCards, TreapNode]
var buildStack: array[0 .. maxCards, int32]
```

Card number k uses node k, so no separate card map is needed.
Packing all node fields into one struct keeps each treap step within a single cache line.

**Treap updates.** Pull refreshes sizes, and push spreads pending reversal to children.

```nim
var randomState: uint32 = 2463534242'u32
proc nextPriority(): uint32 {.inline.} =
  randomState = randomState xor (randomState shl 13)
  randomState = randomState xor (randomState shr 17)
  randomState = randomState xor (randomState shl 5)
  return randomState

proc pullNode(idx: int32) {.inline.} =
  let l = nodes[idx].left
  let r = nodes[idx].right
  nodes[idx].size = nodes[l].size + nodes[r].size + 1
  if l != 0:
    nodes[l].parent = idx
  if r != 0:
    nodes[r].parent = idx

proc flipNode(idx: int32) {.inline.} =
  if idx != 0:
    let tmp = nodes[idx].left
    nodes[idx].left = nodes[idx].right
    nodes[idx].right = tmp
    nodes[idx].rev = nodes[idx].rev xor 1'u8

proc pushNode(idx: int32) {.inline.} =
  if nodes[idx].rev != 0'u8:
    flipNode(nodes[idx].left)
    flipNode(nodes[idx].right)
    nodes[idx].rev = 0'u8
```

Push swaps each child internally and clears the parent flag.
Pull reconnects parent links after any child change.
Neither update changes a subtree size.

**Split, merge, and queries.** Splits isolate a range, queries use sizes and parent links.

```nim
proc mergeTrees(a, b: int32): int32 =
  if a == 0:
    if b != 0:
      nodes[b].parent = 0
    return b
  if b == 0:
    nodes[a].parent = 0
    return a
  if nodes[a].priority > nodes[b].priority:
    pushNode(a)
    let mr = mergeTrees(nodes[a].right, b)
    nodes[a].right = mr
    pullNode(a)
    nodes[a].parent = 0
    return a
  pushNode(b)
  let ml = mergeTrees(a, nodes[b].left)
  nodes[b].left = ml
  pullNode(b)
  nodes[b].parent = 0
  return b

proc splitTree(root, prefixSize: int32, leftRoot, rightRoot: var int32) =
  if root == 0:
    leftRoot = 0
    rightRoot = 0
    return
  pushNode(root)
  let leftSize = nodes[nodes[root].left].size
  if leftSize >= prefixSize:
    var newLeft: int32 = 0
    splitTree(nodes[root].left, prefixSize, leftRoot, newLeft)
    nodes[root].left = newLeft
    pullNode(root)
    nodes[root].parent = 0
    rightRoot = root
  else:
    var newRight: int32 = 0
    splitTree(nodes[root].right, prefixSize - leftSize - 1, newRight, rightRoot)
    nodes[root].right = newRight
    pullNode(root)
    nodes[root].parent = 0
    leftRoot = root
```

Merge keeps the higher priority node as the local root.
Split pushes before descending so sizes reflect the current order.
Both procedures reset the new root parent to zero.

```nim
proc nodeAtPosition(root, position: int32): int32 {.inline.} =
  var cur = root
  var rem = position
  while true:
    pushNode(cur)
    let leftSize = nodes[nodes[cur].left].size
    if rem <= leftSize:
      cur = nodes[cur].left
    elif rem == leftSize + 1:
      return cur
    else:
      rem = rem - leftSize - 1
      cur = nodes[cur].right

proc rankOfNode(idx: int32): int32 {.inline.} =
  var cur = idx
  var ans = nodes[nodes[cur].left].size + 1
  var anc = nodes[cur].parent
  while anc != 0:
    let l = nodes[anc].left
    let leftSize = nodes[l].size
    if nodes[anc].rev != 0'u8:
      if cur == l:
        ans = leftSize + 1 - ans
      else:
        ans = leftSize + nodes[nodes[anc].right].size + 2 - ans
    elif cur != l:
      ans = ans + leftSize + 1
    cur = anc
    anc = nodes[cur].parent
  return ans
```

A position query walks down using subtree sizes.
A card query walks up and flips ranks across flagged ancestors.
The returned node index is the card number.

**Linear build and driver.** A monotone stack builds the initial Cartesian tree in linear time, then the main loop applies each operation.

```nim
proc buildTreap(n: int32): int32 =
  var top: int32 = 0
  for i in 1'i32 .. n:
    nodes[i].priority = nextPriority()
    nodes[i].size = 1
    var lastPopped: int32 = 0
    while top > 0 and nodes[buildStack[top]].priority < nodes[i].priority:
      lastPopped = buildStack[top]
      top -= 1
    nodes[i].left = lastPopped
    if top > 0:
      nodes[buildStack[top]].right = i
    top += 1
    buildStack[top] = i
  let root = buildStack[1]
  var orderIdx: int32 = 1
  buildStack[1] = root
  var postIdx: int32 = 0
  var postOrder: array[0 .. maxCards, int32]
  while orderIdx > 0:
    let u = buildStack[orderIdx]
    orderIdx -= 1
    postIdx += 1
    postOrder[postIdx] = u
    if nodes[u].left != 0:
      orderIdx += 1
      buildStack[orderIdx] = nodes[u].left
    if nodes[u].right != 0:
      orderIdx += 1
      buildStack[orderIdx] = nodes[u].right
  while postIdx > 0:
    pullNode(postOrder[postIdx])
    postIdx -= 1
  nodes[root].parent = 0
  return root

let cardCount = nextInt(inputData, scanPos)
let operationCount = nextInt(inputData, scanPos)
var treapRoot = buildTreap(cardCount)

for op in 0'i32 ..< operationCount:
  let nephew = nextInt(inputData, scanPos)
  if nephew == 1:
    let lPos = nextInt(inputData, scanPos)
    let rPos = nextInt(inputData, scanPos)
    var midTree: int32 = 0
    var tailTree: int32 = 0
    splitTree(treapRoot, rPos, midTree, tailTree)
    var headTree: int32 = 0
    splitTree(midTree, lPos - 1, headTree, midTree)
    if midTree != 0:
      flipNode(midTree)
      nodes[midTree].parent = 0
    treapRoot = mergeTrees(mergeTrees(headTree, midTree), tailTree)
  elif nephew == 2:
    let pos = nextInt(inputData, scanPos)
    writeIntLine(nodeAtPosition(treapRoot, pos))
  else:
    let card = nextInt(inputData, scanPos)
    writeIntLine(rankOfNode(card))

flushOut()
```

Two splits isolate the reversed range.
Swapping children marks the reversal without touching the range.
All answers leave through the single block buffer.

## Complexity

Each operation performs a constant number of treap traversals.

| phase | time | space |
|---|---|---|
| build | merge each card once | one node per card |
| reverse | two splits and two merges | recursion stack |
| query | one tree traversal | recursion stack |
| output | one flush per block | block buffer |

Treap height drives every operation cost.

| measure | Big O |
|---|---|
| time | O(q log n) expected |
| space | O(n) |

Reversing a list directly would cost O(n) per operation, which is slower.
The treap turns range reversal into pointer swaps, which is the takeaway.

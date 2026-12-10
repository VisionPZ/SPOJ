# PRENDON — Prendonians (SPOJ)

<https://www.spoj.com/problems/PRENDON/>

## Problem

Each three-word record gives a person's own name, gender, and two parents. Decide whether all records form one connected family tree that obeys the marriage rules.

Input starts with T. Each case starts with N, then N lines of three lowercase words. The suffix `jk` marks a male child and `gvw` marks a female child; both parent words carry that suffix. Output `YES` or `NO` for each case.

| item | bound |
|---|---|
| cases T | 1 to 30 |
| people N | 1 to 1000 |
| word length | up to 1000 characters |
| judge limit | 100 ms, 1536 MB |

The first word of each record is unique. A parent may be named without having a record of their own.

Sample input:

```
1
3
docs afegvw fegvw
draw rridajk cajk
pito docsjk drawjk
```

Sample output:

```
YES
```

## Idea

Treat each record like a card in a genealogy box, then check the family rules while sorting the cards. The key move is to give every name, listed or not, one integer id, so the checks run on arrays instead of repeated string lookups.

The algorithm strips each suffix to recover the two parents and the child's gender. One hash table assigns the ids. Partner pairs, parent pairs, the cycle check, and the relatedness check all work on those ids. A parent without a record still gets an id, because two records can share that parent and become related through it.

Checking every pair of people would cost O(N²) per case. One hash pass plus linear scans keep each case near O(N), which fits the tight limit.

## Why It Works

1. Both parent words must share one suffix, and the remaining names must be nonempty and different.
2. Each parent has one partner, recorded by the children they share.
3. Two known males cannot form a couple.
4. Siblings share the same parent pair, so equal parent pairs forbid a marriage.
5. A cycle in parent-to-child links would make someone an ancestor of themselves.
6. Union-find on every name in any record proves that all listed people are related.

| term | meaning |
|---|---|
| `getNameId` | returns the integer id of a name, creating one on first use |
| `genderOf` | gender of every listed person, by id |
| `partnerOf` | the single partner id of each name |
| `ownPairKey` | sorted parent pair of each listed person, as one integer |
| `firstChild` | head of the parent-to-child edge list |
| `unionParent` | union-find parents over all names seen |

Unlisted parents still receive an id, since two records can share such a parent and become related through them.

For the sample, docs is female with parents afe and fe. Draw is male with parents rrida and ca. Pito is male with parents docs and draw.

| check | result |
|---|---|
| suffixes on all three records | consistent |
| couple docs and draw | female and male |
| partner sets | docs paired only with draw |
| parent cycle | none |
| relatedness | docs, draw, pito share one component |

All rules hold, so the answer is `YES`.

The cycle check peels parents with no listed parent, one layer at a time. If any listed person remains, a cycle exists.

## Code

**Word scanner and id map.** The scanner returns slices of the one input buffer, and the id helper maps a name to a dense integer.

```nim
proc isLowerLetter(character: char): bool =
  return character >= 'a' and character <= 'z'

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and not isLowerLetter(data[pos]):
    pos += 1
  let wordStart = pos
  while pos < data.len and isLowerLetter(data[pos]):
    pos += 1
  if pos == wordStart:
    return ""
  return data[wordStart ..< pos]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

```

**Name ids and union-find roots.** Both helpers walk small integer arrays.

```nim
proc getNameId(nameIds: var Table[string, int], nameCount: var int,
               name: string): int =
  if nameIds.hasKey(name):
    return nameIds[name]
  let freshId = nameCount
  nameIds[name] = freshId
  nameCount += 1
  return freshId

proc findRoot(unionParent: var seq[int], node: int): int =
  var current = node
  while unionParent[current] != current:
    current = unionParent[current]
  var compress = node
  while unionParent[compress] != compress:
    let nextNode = unionParent[compress]
    unionParent[compress] = current
    compress = nextNode
  return current

```

**Reading one case.** Each record is parsed once; the suffix decides the child's gender.

```nim
  for personIndex in 0 .. personCount - 1:
    let ownWord = nextWord(inputData, scanPos)
    let firstWord = nextWord(inputData, scanPos)
    let secondWord = nextWord(inputData, scanPos)
    var firstSuffixLength = 0
    var secondSuffixLength = 0
    let firstParent = parentName(firstWord, firstSuffixLength)
    let secondParent = parentName(secondWord, secondSuffixLength)
    if firstSuffixLength == 0 or secondSuffixLength == 0 or
       firstSuffixLength != secondSuffixLength:
      isValid = false
    if firstParent.len == 0 or secondParent.len == 0 or firstParent == secondParent:
      isValid = false
    let ownId = getNameId(nameIds, nameCount, ownWord)
    if listed[ownId]:
      isValid = false
    listed[ownId] = true
    if firstSuffixLength == 2:
      genderOf[ownId] = int8(maleGender)
    elif firstSuffixLength == 3:
      genderOf[ownId] = int8(femaleGender)
    else:
      genderOf[ownId] = int8(noGender)
    ownIds[personIndex] = ownId
    firstParentIds[personIndex] = getNameId(nameIds, nameCount, firstParent)
    secondParentIds[personIndex] = getNameId(nameIds, nameCount, secondParent)

```

**Partner and gender checks.** A partner conflict or two known males stop the case early.

```nim
    var partnerOf = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      partnerOf[nameIndex] = -1
    for personIndex in 0 .. personCount - 1:
      let firstParent = firstParentIds[personIndex]
      let secondParent = secondParentIds[personIndex]
      if partnerOf[firstParent] != -1 and partnerOf[firstParent] != secondParent:
        isValid = false
        break
      if partnerOf[secondParent] != -1 and partnerOf[secondParent] != firstParent:
        isValid = false
        break
      partnerOf[firstParent] = secondParent
      partnerOf[secondParent] = firstParent
      if listed[firstParent] and listed[secondParent] and
         genderOf[firstParent] == int8(maleGender) and
         genderOf[secondParent] == int8(maleGender):
        isValid = false
        break

```

**Cycle check.** The queue peels people whose listed parents are already gone.

```nim
    var firstChild = newSeq[int](nameLimit)
    var nextEdge = newSeq[int](2 * personCount + 2)
    var edgeTarget = newSeq[int](2 * personCount + 2)
    var indegree = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      firstChild[nameIndex] = -1
    var edgeCount = 0
    for personIndex in 0 .. personCount - 1:
      let ownId = ownIds[personIndex]
      for parentIndex in 0 .. 1:
        var parentId = firstParentIds[personIndex]
        if parentIndex == 1:
          parentId = secondParentIds[personIndex]
        if listed[parentId]:
          edgeTarget[edgeCount] = ownId
          nextEdge[edgeCount] = firstChild[parentId]
          firstChild[parentId] = edgeCount
          indegree[ownId] += 1
          edgeCount += 1
    var queue = newSeq[int](personCount)
    var queueHead = 0
    var queueTail = 0
    for personIndex in 0 .. personCount - 1:
      if indegree[ownIds[personIndex]] == 0:
        queue[queueTail] = ownIds[personIndex]
        queueTail += 1
    var processedCount = 0
    while queueHead < queueTail:
      let currentId = queue[queueHead]
      queueHead += 1
      processedCount += 1
      var edgeIndex = firstChild[currentId]
      while edgeIndex != -1:
        let childId = edgeTarget[edgeIndex]
        indegree[childId] -= 1
        if indegree[childId] == 0:
          queue[queueTail] = childId
          queueTail += 1
        edgeIndex = nextEdge[edgeIndex]
    if processedCount != personCount:
      isValid = false

```

**Relatedness check.** Union-find connects every child to both parents, then compares roots.

```nim
    var unionParent = newSeq[int](nameLimit)
    for nameIndex in 0 .. nameLimit - 1:
      unionParent[nameIndex] = nameIndex

    for personIndex in 0 .. personCount - 1:
      let ownRoot = findRoot(unionParent, ownIds[personIndex])
      let firstRoot = findRoot(unionParent, firstParentIds[personIndex])
      if ownRoot != firstRoot:
        unionParent[firstRoot] = ownRoot
      let secondRoot = findRoot(unionParent, secondParentIds[personIndex])
      let mergedRoot = findRoot(unionParent, ownIds[personIndex])
      if mergedRoot != secondRoot:
        unionParent[secondRoot] = mergedRoot
    let baseRoot = findRoot(unionParent, ownIds[0])
    for personIndex in 1 .. personCount - 1:
      if findRoot(unionParent, ownIds[personIndex]) != baseRoot:
        isValid = false
        break

```

## Complexity

Every phase is linear in the number of names plus the word bytes.

| phase | time | space |
|---|---|---|
| read and id names | O(total word bytes) | O(names) |
| partner and gender checks | O(N) | O(names) |
| parent-pair keys | O(N) | O(names) |
| cycle check | O(N) | O(N) |
| union-find | O(N α(N)) | O(names) |

| measure | Big O |
|---|---|
| time | O(total word bytes + N α(N)) |
| space | O(names) |

Comparing every pair of people would cost O(N²); the integer ids remove that factor.

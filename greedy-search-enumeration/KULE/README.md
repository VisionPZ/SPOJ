# KULE — Spheres (SPOJ)

<https://www.spoj.com/problems/KULE/>

## Problem

Among n numbered spheres exactly one has a different weight, either heavier or lighter, and a balance scale reports which pan is heavier. The program asks weighings and must name the odd sphere, with a minus sign when that sphere is lighter.

Input is n, then one reply line per weighing: `LEFT`, `RIGHT` or `EQUAL`. Output is a sequence of `WEIGHT` lines and a final `ANSWER` line. Each `WEIGHT` line names the same count of spheres on both pans.

| Item | Bound |
|---|---|
| Spheres n | 3 to 100000 |
| Replies per weighing | LEFT, RIGHT or EQUAL |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sphere count is the only size that matters, and one weighing is cheap, so the design spends weighings and keeps memory linear.

The sample dialogue, with the judge replies written as input lines:

```
3
LEFT
EQUAL
```

```
WEIGHT 1 1 2
WEIGHT 1 1 3
ANSWER -2
```

## Idea

A balance reply is a three-way signal. A good weighing deletes two thirds of the suspects, like crossing two thirds of a name list off after every question.

The program tracks what each sphere could still be. A sphere is an open suspect (it could be heavy or light), a heavy suspect, or a light suspect. Every possible state predicts exactly one reply for a planned weighing, so after the reply the program keeps only the states that match.

Each weighing costs one pass over the remaining suspects. The suspect set shrinks by about a factor of three, so about log3(2n) weighings settle the state. That is 12 weighings at n = 100000. Comparing one sphere at a time against a known honest sphere needs up to n weighings.

The takeaway: a ternary reply is worth a ternary search.

## Why It Works

1. Exactly one state is true: one sphere is odd and it is either heavy or light.
2. In the open phase all suspects are alike. Putting s spheres on each pan sends s states to `LEFT`, s to `RIGHT` and 2r to `EQUAL`, where r is the number left off.
3. A heavy suspect on the left pan and a light suspect on the right pan both produce `LEFT`. One weighing therefore tests two directions at once.
4. The split keeps the largest outcome bucket near a third of the possibilities, which is the best a ternary reply allows.
5. When one or two possibilities remain, one last comparison against a known honest sphere, or between the two suspects, separates them.

The main terms:

| Term | Meaning |
|---|---|
| `candidateList` | spheres that can still be odd in either direction |
| `heavyList` | spheres that can only be heavier |
| `lightList` | spheres that can only be lighter |
| `groupSize` | `(currentCount + 1) div 3`, spheres per pan in the open phase |
| `targetCount` | `(totalCount + 1) div 3`, the wanted size of one outcome bucket |

The table names the quantities that drive every split.

A script trace for n = 27 with the odd sphere lighter:

```
n=27, odd sphere=20 (lighter)
   1 WEIGHT 9 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 -> EQUAL
     candidates now [19, 20, 21, 22, 23, 24, 25, 26, 27]
   2 WEIGHT 3 19 20 21 22 23 24       -> RIGHT
     could be heavy [22, 23, 24], could be light [19, 20, 21]
   3 WEIGHT 2 22 19 23 20             -> LEFT
     could be heavy [22], could be light [20]
   4 WEIGHT 1 22 1                    -> EQUAL
  ANSWER -20  (4 weighings)
```

The first reply drops 18 spheres, and the last comparison against sphere 1 closes the case.

## Code

**Reply reader.** Any surrounding spaces, tabs or carriage returns are stripped, so odd byte shapes still parse.

```nim
proc nextCleanLine(): string =
  var line = ""
  while readLine(stdin, line):
    var first = 0
    var last = line.len - 1
    while first <= last and line[first] in {' ', '\t', '\r'}:
      inc first
    while last >= first and line[last] in {' ', '\t', '\r'}:
      dec last
    if first <= last:
      return line[first..last]
  return ""
```

One line per call, and the cost is the line length.

**Weighing writer.** One string per weighing, then a flush so the judge can reply.

```nim
proc emitWeighing(leftList, rightList: seq[int]) =
  var line = "WEIGHT "
  line.add $leftList.len
  for id in leftList:
    line.add ' '
    line.add $id
  for id in rightList:
    line.add ' '
    line.add $id
  line.add '\n'
  stdout.write line
  stdout.flushFile()
```

The flush per weighing is required by the interactive protocol, and there are only about a dozen of them.

**Open phase.** Split the suspects into three parts and weigh two of them.

```nim
while candidateList.len >= 2:
  let currentCount = candidateList.len
  let groupSize = max(1, (currentCount + 1) div 3)
  let leftList = candidateList[0..<groupSize]
  let rightList = candidateList[groupSize..<2 * groupSize]
  let restList = candidateList[2 * groupSize..<currentCount]
  emitWeighing(leftList, rightList)
  let response = readResponse()
  if response == "EQUAL":
    candidateList = restList
    if candidateList.len == 0:
      candidateList = @[leftList[0]]
  else:
    if response == "LEFT":
      heavyList = leftList
      lightList = rightList
    else:
      heavyList = rightList
      lightList = leftList
    break
```

`groupSize` is about a third, so the untouched part and each pan hold comparable counts. A non-equal reply turns the two pans into a heavy list and a light list.

**Heavy/light phase.** Equal counts of heavy and light suspects go on each pan.

```nim
while heavyList.len + lightList.len > 2:
  let heavyCount = heavyList.len
  let lightCount = lightList.len
  let totalCount = heavyCount + lightCount
  let targetCount = (totalCount + 1) div 3
  var heavyLeft = min(heavyCount div 2, (targetCount + 1) div 2)
  var lightLeft = min(lightCount div 2, targetCount - heavyLeft)
  if heavyLeft + lightLeft < targetCount:
    heavyLeft = min(heavyCount div 2, targetCount - lightLeft)
  var leftList = heavyList[0..<heavyLeft]
  leftList.add lightList[0..<lightLeft]
  var rightList = heavyList[heavyLeft..<2 * heavyLeft]
  rightList.add lightList[lightLeft..<2 * lightLeft]
  emitWeighing(leftList, rightList)
  let response = readResponse()
  if response == "LEFT":
    heavyList = heavyList[0..<heavyLeft]
    lightList = lightList[lightLeft..<2 * lightLeft]
  elif response == "RIGHT":
    heavyList = heavyList[heavyLeft..<2 * heavyLeft]
    lightList = lightList[0..<lightLeft]
  else:
    heavyList = heavyList[2 * heavyLeft..<heavyCount]
    lightList = lightList[2 * lightLeft..<lightCount]
```

The pan counts match by construction, `heavyLeft + lightLeft` on each side, and each reply keeps one bucket of about a third.

**Last comparison.** Two heavy suspects settle with one weighing.

```nim
elif heavyList.len == 2:
  let firstSuspect = heavyList[0]
  let secondSuspect = heavyList[1]
  emitWeighing(@[firstSuspect], @[secondSuspect])
  let response = readResponse()
  if response == "LEFT":
    answer = firstSuspect
  else:
    answer = secondSuspect
```

A `LEFT` reply means the left sphere is the heavy one, and `RIGHT` means the right one.

**Answer.** The sign carries the direction.

```nim
var answerLine = "ANSWER "
answerLine.add $answer
answerLine.add '\n'
stdout.write answerLine
stdout.flushFile()
```

A light sphere is printed with a minus sign, as in the sample.

## Complexity

One pass over the shrinking suspect set per weighing, with a constant number of weighings.

| Phase | Time | Space |
|---|---|---|
| Read replies | O(reply bytes) | O(1) |
| Open phase | O(n) total | O(n) |
| Heavy/light phase | O(n) total | O(n) |
| Output | O(output bytes) | O(output bytes) |

Each phase sums a geometric series of sizes, so the total is linear.

| Measure | Big O |
|---|---|
| Time | `O(n)` |
| Space | `O(n)` |

Comparing one sphere at a time is `O(n^2)` in the worst case, and the ternary split is what removes the extra factor.

# MESS — Messy Administration (SPOJ)

https://www.spoj.com/problems/MESS/

## Problem

The printouts mix registration facts with questions about students. Each fact ties a student to a section or a semester. Some facts tie two students together as sharing a section, a semester, or a whole class. Answer each question with the strongest claim the facts seen so far support, and never guess.

Input contract: one test case. Lines starting with `!` are facts, lines starting with `?` are questions, and a line `END` stops the case. A student id is a 6-digit sciper number, a semester is an integer from 1 to 10, and a section is a single word.

Output contract: one answer line per question, using the exact phrasings below.

| Question | Possible answers |
|---|---|
| What does a student study | `ID studies SECTION`, `Sorry, I have no clue yet` |
| Which semester will a student enter | `ID enters semester N`, `Sorry, I have no clue yet` |
| Are two students classmates | `Yes, A and B are classmates`, `No, this is not possible`, `Possible, given that A and B study the same subject`, `Possible, given that A and B are in the same semester`, `Sorry, I have no clue yet` |

| Constraint | Value |
|---|---|
| printout sentences | at most 1000 |
| questions | at most 500 |
| semester | 1 to 10 |
| student id | 6-digit sciper |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample input:

```text
! 166554 and 175129 chose the same studies
! 175129 and 170113 are in same semester
! 166554 studies electronics
! 169983 and 170113 chose the same studies
? Are 170113 and 169983 classmates
! 169983 enters semester 9
! 175129 and 169983 are in same semester
? Which semester will 170113 enter
? Are 169983 and 170113 classmates
? Which semester will 166554 enter
? What does 175129 study
! 169983 studies communicationsystems
? Are 166554 and 169983 classmate
END
```

Sample output:

```text
Possible, given that 170113 and 169983 study the same subject
170113 enters semester 9
Yes, 169983 and 170113 are classmates
Sorry, I have no clue yet
175129 studies electronics
No, this is not possible
```

## Idea

Keep two separate team sheets, one for subject and one for semester. When a sentence says two students share a subject, staple their piles of name tags together on the subject sheet. Do the same on the semester sheet for a shared semester. When a sentence prints someone's subject or semester, write it on the top card of that pile.

This is a union-find (disjoint-set) structure, one forest per attribute, with path compression and union by size. Each line costs about one inverse-Ackermann step, which is effectively constant. Rebuilding the full equivalence relation from all earlier sentences after every question would cost O(lines) per question and O(lines squared) overall.

For a classmate question, compare the two piles in each sheet. Same pile means proven equal. Two piles with different written labels mean proven different. Anything else is unknown. Take the first answer in priority order that the evidence supports.

The takeaway: two small forests answer every question in one pass.

## Why It Works

1. A printout sentence is an equality between two students for one attribute. Equality is transitive, so a forest of equal groups holds exactly what has been proven.
2. A group carries at most one written label, and every member of the group must have that value. Stating a value writes it once on the group root.
3. Two students are classmates exactly when both attribute groups match. A proven difference in either attribute rules it out, and a match in one attribute gives the matching "possible" answer.
4. Each line is applied in order and questions read only the state built from earlier lines, so no answer can depend on future printouts.

| Evidence between two groups | Conclusion |
|---|---|
| same group | proven equal |
| different written labels | proven different |
| one or both labels missing | unknown |

A worked example, generated with the oracle on a small input:

```text
! 111111 and 222222 chose the same studies
! 222222 studies math
? Which semester will 111111 enter
? What does 111111 study
! 333333 studies math
? Are 111111 and 333333 classmates
! 111111 and 444444 are in same semester
? Are 111111 and 444444 classmates
! 444444 enters semester 7
? Are 111111 and 444444 classmates
! 333333 enters semester 7
? Are 111111 and 333333 classmates
! 555555 studies physics
? Are 111111 and 555555 classmates
END
```

```text
Sorry, I have no clue yet
111111 studies math
Possible, given that 111111 and 333333 study the same subject
Possible, given that 111111 and 444444 are in the same semester
Possible, given that 111111 and 444444 are in the same semester
Yes, 111111 and 333333 are classmates
No, this is not possible
```

The last `Yes` deserves a second look. The two students sit in different semester groups, yet both groups carry the label 7. The semesters are therefore known equal.

## Code

A new student gets one index that both forests share:

```nim
proc registerStudent(sciper: int): int =
  if studentSlot[sciper] != 0:
    return studentSlot[sciper] - 1
  let index = studentCount
  studentSlot[sciper] = index + 1
  inc studentCount
  sectionParent.add index
  sectionSize.add 1
  sectionName.add ""
  semesterParent.add index
  semesterSize.add 1
  semesterNumber.add 0
  index
```

The sciper is looked up in a direct table of one million slots, so no hash container is involved.

Find walks to the root, then compresses the path in a second pass:

```nim
proc findRoot(parent: var seq[int], node: int): int =
  var root = node
  while parent[root] != root:
    root = parent[root]
  var walk = node
  while parent[walk] != walk:
    let step = parent[walk]
    parent[walk] = root
    walk = step
  root
```

The iterative walk keeps the stack flat, whatever the input length.

Union by size keeps trees shallow, and the known label survives the merge:

```nim
proc joinSection(leftIndex: int, rightIndex: int) =
  let leftRoot = findRoot(sectionParent, leftIndex)
  let rightRoot = findRoot(sectionParent, rightIndex)
  if leftRoot == rightRoot:
    return
  let leftName = sectionName[leftRoot]
  let rightName = sectionName[rightRoot]
  let keptName = if leftName.len > 0: leftName else: rightName
  let mergedRoot = joinGroups(sectionParent, sectionSize, leftRoot, rightRoot)
  sectionName[mergedRoot] = keptName
```

The semester merge is the same shape with an integer label, where 0 means unknown.

A relation returns 0 for same, 1 for different, and 2 for unknown:

```nim
proc sectionRelation(leftIndex: int, rightIndex: int): int =
  let leftRoot = findRoot(sectionParent, leftIndex)
  let rightRoot = findRoot(sectionParent, rightIndex)
  if leftRoot == rightRoot:
    return 0
  let leftName = sectionName[leftRoot]
  let rightName = sectionName[rightRoot]
  if leftName.len > 0 and rightName.len > 0:
    if leftName == rightName:
      return 0
    return 1
  2
```

Two different groups with the same label still count as equal, because the label is the subject itself.

The classmate answer follows the stated priority:

```nim
      if sectionState == 0 and semesterState == 0:
        outputBuffer.add "Yes, "
        outputBuffer.add leftText
        outputBuffer.add " and "
        outputBuffer.add rightText
        outputBuffer.add " are classmates\n"
      elif sectionState == 1 or semesterState == 1:
        outputBuffer.add "No, this is not possible\n"
      elif sectionState == 0:
        outputBuffer.add "Possible, given that "
        outputBuffer.add leftText
        outputBuffer.add " and "
        outputBuffer.add rightText
        outputBuffer.add " study the same subject\n"
      elif semesterState == 0:
        outputBuffer.add "Possible, given that "
        outputBuffer.add leftText
        outputBuffer.add " and "
        outputBuffer.add rightText
        outputBuffer.add " are in the same semester\n"
      else:
        outputBuffer.add "Sorry, I have no clue yet\n"
```

The `Yes` line needs both relations equal, the `No` line needs one proven difference, and the two `Possible` lines need one match.

Input is read line by line and the answers are collected in one buffer:

```nim
while readLine(stdin, inputLine):
  let fields = inputLine.splitWhitespace()
  if fields.len == 0:
    continue
  if fields[0] == "END":
    break
```

`splitWhitespace` drops empty tokens, so padded lines, tabs and carriage returns all parse the same way.

## Complexity

Let L be the number of input lines, S the number of distinct students, and A the total answer bytes.

| Phase | Time | Space |
|---|---|---|
| read and parse | O(L) | O(1) extra |
| union | O(alpha(S)) amortized | O(S) |
| question | O(alpha(S) + answer length) | O(A) for the buffer |
| total | O(L alpha(S) + A) | O(S + 1000000 + A) |

Big O: O(L alpha(S) + A) time and O(S + A) space, with the fixed one-million-slot sciper table.

The naive form re-derives every equality from all earlier sentences per question, which is O(L) per question and O(L squared) overall.

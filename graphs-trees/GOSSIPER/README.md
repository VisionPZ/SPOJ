# GOSSIPER - Gossipers (SPOJ)

<https://www.spoj.com/problems/GOSSIPER/>

## Problem

Every morning each gossiper learns one fresh rumor, and every meeting swaps all rumors the two participants have heard so far. Given the N gossipers and the M meetings in chronological order, decide whether all N rumors reach all N people by the end of the day.

The input holds several test cases separated by blank lines, and `0 0` ends the file. Each case gives N and M, then N names, then M meeting lines with two distinct names. Print `YES` or `NO` per case.

Limits per test case:

| item | bound |
|---|---|
| gossipers N | 1 to 2100 |
| meetings M | 1 to 12000 |
| names | single words of letters |
| test cases | until `0 0` |

The bit set is sized for the largest N.

Sample:

```
3 3
Alice
Bob
Cindy
Alice Bob
Bob Cindy
Cindy Alice

4 4
Kirk
Lucy
Mike
Nancy
Kirk Lucy
Lucy Mike
Mike Nancy
Nancy Lucy

0 0
```

Output:

```
YES
NO
```

## Idea

Give every person a checklist with one tick per rumor heard. A meeting replaces both checklists with their union, and the day is complete when every checklist holds all N ticks. A checklist is a bit set: 2100 bits fit in 33 machine words, so one meeting costs 66 word ORs. Following each rumor separately across all meetings would cost O(N) work per rumor per meeting.

## Why It Works

1. Gossiper i begins with only rumor i, so bit i starts set.
2. A meeting exchanges everything both know, so both sets become the union.
3. The first OR updates the first set, and the second OR copies that union into the second set.
4. Union keeps every bit that either side had, so no rumor is lost or invented.
5. After all meetings the sets match reality, and the answer is `YES` exactly when each set equals the full set.

The terms used below:

| term | meaning |
|---|---|
| `knownGossips[person]` | bits of the rumors that person has heard |
| `allGossips` | bits 0 to N-1 set |
| `indexOfName` | name to gossiper index |

The first two are bit sets, so the final check is one comparison per person.

A script printed this trace for two small cases:

```
people A B C; meetings A-B, B-C, C-A
  start  A={A}  B={B}  C={C}
  A-B    A={A,B}  B={A,B}  C={C}
  B-C    A={A,B}  B={A,B,C}  C={A,B,C}
  C-A    A={A,B,C}  B={A,B,C}  C={A,B,C}
  answer YES
people A B C D; meetings A-B, C-D, B-C
  start  A={A}  B={B}  C={C}  D={D}
  A-B    A={A,B}  B={A,B}  C={C}  D={D}
  C-D    A={A,B}  B={A,B}  C={C,D}  D={C,D}
  B-C    A={A,B}  B={A,B,C,D}  C={A,B,C,D}  D={C,D}
  answer NO
```

The second graph is connected, yet A never meets anyone after B-C, so A misses the rumors of C and D.

## Code

Seeding one person's set at the start of a case:

```cpp
      knownGossips[person].reset();
      knownGossips[person].set(person);
```

Exchange at one meeting, both sides ending with the union:

```cpp
      knownGossips[first] |= knownGossips[second];
      knownGossips[second] |= knownGossips[first];
```

Verdict for one case:

```cpp
    std::cout << (everyoneKnowsAll ? "YES" : "NO") << '\n';
```

## Complexity

Cost per phase:

| phase | time | space |
|---|---|---|
| one meeting | O(N/64) | O(1) |
| one case | O(N·M/64) | O(N²/64) bits |

Total cost in Big O:

| measure | Big O |
|---|---|
| time | O(N·M/64) per case |
| space | O(N²/64) bits |

The naive per-rumor spread costs O(N·M) per case, N times more.

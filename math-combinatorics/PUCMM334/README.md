# PUCMM334 - Hats (SPOJ)

<https://www.spoj.com/problems/PUCMM334/>

## Problem

N people wear black or white hats. Each person reports how many white hats the others wear. Recover the total number of white hats, or -1 if no assignment produces those reports.

| item | bound |
|---|---|
| people N | 2 to 100 |
| each report | number of white hats seen, 0 to N-1 |

Sample:

```
3
2 1 1
```

Output:

```
2
```

## Idea

Let W be the number of white hats. A person wearing white sees W-1 white hats, a person wearing black sees W. So a valid W must appear in the reports exactly as: W reports of W-1 (the white wearers) and N-W reports of W (the black wearers), with no other value present. Try every W from 0 to N and keep the one that satisfies all three conditions; if none or several do, print -1.

## Why It Works

1. Every report is either W-1 or W, because each person sees all white hats except possibly their own.
2. Exactly W people wear white, so exactly W reports equal W-1, and the remaining N-W reports equal W.
3. Conversely, if the reports split that way for some W, assigning white hats to the W people who reported W-1 realizes the situation.
4. Two different W cannot both pass: all reports would have to equal the smaller one, forcing that W to be 0 (otherwise W-1 is missing) and the larger to be N (since all N reports equal it), which needs N = 1, impossible.
5. Hence the passing W is unique, and requiring exactly one solution rejects every inconsistent input.

| term | meaning |
|---|---|
| `personCount` | N |
| `buckets` | occurrences of each report, shifted by one |
| `white` | candidate total W |

## Code

```cpp
  int buckets[102] = {0};
  int outside = 0;
  for (int index = 0; index < personCount; index++) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    if (value >= -1 && value <= personCount) {
      buckets[value + 1]++;
    } else {
      outside++;
    }
  }
```

```cpp
    for (int white = 0; white <= personCount; white++) {
      if (buckets[white] == white && buckets[white + 1] == personCount - white) {
        answer = white;
        solutions++;
      }
    }
```

```cpp
  if (solutions != 1) answer = -1;
  std::printf("%d\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| reading N reports | O(N) | O(N) |
| testing N+1 candidates | O(N) | O(1) |
| total | O(N) | O(N) |

With N at most 100 the whole check is under 10^4 operations.

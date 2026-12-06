# CNHARD — CN Tower (Hard) (SPOJ)

<https://www.spoj.com/problems/CNHARD/>

## Problem

Christy stands in one spot in a rotating restaurant and photographs landmarks as they pass. She can choose where to stand, but then she does not move. The restaurant turns 360° in 72 minutes. She arrives at 9:36 pm and must leave at midnight, so it makes exactly two turns. A flash recharge blocks the next photo. Given the compass angles and the recharge time, find the minimum seconds she must stay, or say it is impossible.

**Input** — first line: number of test cases. For each test case, the first line is n (1 ≤ n ≤ 1000). Then come n lines with a landmark name and a compass angle in degrees (at most two decimal places). The last line holds the flash charge time in seconds.

**Output** — one line per test case: the minimum whole seconds she must remain, rounded up, or `not possible`.

Several landmarks may share the same angle. Each still needs its own photo.

| | |
|---|---|
| n | 1 … 1000 |
| Angle | 0.00 … 360.00, at most 2 decimals |
| Flash charge | any non-negative integer seconds |
| Rotation | 12 seconds per degree |
| Stay window | 8640 seconds = exactly two revolutions |
| Time limit | 10 s |
| Memory limit | 256 MB |

```
Input:
1
5
CasaLoma 231.0
OntarioParliament 123.0
SkyDome 75.0
RoyalYorkHotel 340.0
PearsonAirport 165.0
10

Output:
3022
```

## Idea

Think of two laps around a circular track. A landmark is photographed on lap 1 when the flash is ready as it passes. If the flash is still charging, the landmark is photographed on lap 2, one full turn later.

The key quantity is the flash angle `q = ceil(100 * charge / 12)` in centidegrees. It is the smallest angle the restaurant must turn while the flash recharges. Two neighbouring landmarks closer than `q` cannot both use the same lap, so their lap numbers differ.

Consecutive landmarks with gaps below `q` form a cluster. Inside a cluster the laps alternate, so three landmarks spanning less than `q` make the case impossible. Between clusters the gap is at least `q`, so the next lap can be chosen freely.

For every possible starting landmark, the program builds the circular distances and cuts them into clusters. It tries the one or two ways the first forced lap-2 landmark can occur, then walks the later clusters. A cluster that ends too late must put its last landmark on lap 2; otherwise it ends on lap 1. The last lap-2 angle gives the last photo time. Add the final recharge and round up once. Trying every start costs `O(n²)` per case, where a subset search would cost `2ⁿ`.

A landmark is never waited for: it is caught on this lap or the next.

## Why It Works

1. **Exactly two laps.** She arrives at 9:36 pm and the restaurant closes at midnight, 144 minutes later. One turn takes 72 minutes, so she sees every angle exactly twice.
2. **Flash angle.** A full turn is 12 seconds per degree, so the flash needs `charge / 12` degrees. With angles in centidegrees the smallest legal gap is `q = ceil(100 * charge / 12)`.
3. **Same-lap spacing.** Two photos on one lap must be at least `q` apart. If they are closer, the second landmark passes while the flash is still charging and must move to the other lap.
4. **Cluster alternation.** In a run of consecutive gaps below `q`, each neighbouring pair needs different laps. The run is therefore a two-colouring, forced up to swapping lap 1 and lap 2. Three landmarks inside `q` need three colours, so that case is impossible.
5. **Free boundaries.** A gap of at least `q` separates clusters. Any landmark after it can keep the lap or switch, with no flash conflict across the boundary.
6. **Hand-over.** The last lap-1 photo is at angle `L`; the first lap-2 photo is at angle `F`. The restaurant turns `360 + F - L` degrees between them, so the flash is ready exactly when `36000 + F - L ≥ q`.
7. **Start choice.** She may face any direction at time zero. Facing a landmark is never worse than facing empty space, so the program tries each landmark as the first photo.
8. **One rounding.** The last photo plus the final recharge is a time in centiseconds. The program rounds that single total up; rounding each gap first would add up to a second per gap.

| Symbol | Meaning |
|---|---|
| `q` | `ceil(100 * charge / 12)` centidegrees the flash needs |
| `gap` | angular distance between two sorted landmarks |
| lap-1 photo | `12 * angle` centiseconds |
| lap-2 photo | `12 * (36000 + angle)` centiseconds |
| answer | `ceil((last photo + 100 * charge) / 100)` seconds |

The sample works because every gap is larger than the flash angle, so all five photos fit on lap 1.

A small two-lap example shows the cluster rule. Use angles 0.00, 0.00, 0.25, 0.45, 0.95 degrees and a 3-second charge. Then `q = 25` centidegrees = 0.25°.

| Angle | Lap | Photo time |
|---|---|---|
| 0.00 | 1 | 0.00 s |
| 0.45 | 1 | 5.40 s |
| 0.95 | 1 | 11.40 s |
| 0.00 | 2 | 4320.00 s |
| 0.25 | 2 | 4323.00 s |

The two landmarks at 0.00 cannot share a lap, so one waits for lap 2. The lap-2 pair is 0.25° apart, exactly the flash limit. The hand-over from 0.95 to 360.00 turns 359.05° = 4308.6 s. The last photo is at 4323 s; the final recharge adds 3 s, giving 4326 s.

## Code

```c
static int parseAngle(const char *text) {
    int position = 0;
    int hundredths = 0;
    while (text[position] >= '0' && text[position] <= '9') {
        hundredths = hundredths * 10 + (text[position] - '0');
        position++;
    }
    hundredths *= 100;
    if (text[position] == '.') {
        position++;
        int place = 100;
        while (text[position] >= '0' && text[position] <= '9') {
            place /= 10;
            hundredths += (text[position] - '0') * place;
            position++;
        }
    }
    return hundredths;
}
```

Converts the angle text to integer centidegrees. It accepts `0`, `75`, `75.5` and `360.00`, and never uses floating point.

```c
    for (int offset = 0; offset < landmarkCount; offset++) {
        int source = start + offset;
        if (source >= landmarkCount) {
            distanceTo[offset] = angles[source - landmarkCount] + FULL_TURN - angles[start];
        } else {
            distanceTo[offset] = angles[source] - angles[start];
        }
    }

    int componentCount = 0;
    int position = 0;
    while (position < landmarkCount) {
        int end = position;
        while (end + 1 < landmarkCount &&
               distanceTo[end + 1] - distanceTo[end] < minimumGap) {
            end++;
        }
        componentLeft[componentCount] = position;
        componentRight[componentCount] = end;
        componentCount++;
        position = end + 1;
    }

    for (int component = 0; component < componentCount; component++) {
        int left = componentLeft[component];
        int right = componentRight[component];
        for (int index = left; index + 2 <= right; index++) {
            if (distanceTo[index + 2] - distanceTo[index] < minimumGap) {
                return -1;
            }
        }
    }
```

Rotates the sorted circle to the chosen start, then cuts it into clusters of gaps below `minimumGap`. Three landmarks inside one cluster span less than `minimumGap` on one side, so the start is impossible.

```c
    int firstTwoChoices[2][3];
    int choiceCount;
    if (firstLong == 0) {
        firstTwoChoices[0][0] = 1;
        firstTwoChoices[0][1] = 0;
        firstTwoChoices[0][2] = 1;
        choiceCount = 1;
    } else {
        int longLeft = componentLeft[firstLong];
        firstTwoChoices[0][0] = longLeft;
        firstTwoChoices[0][1] = firstLong;
        firstTwoChoices[0][2] = 2;
        firstTwoChoices[1][0] = longLeft + 1;
        firstTwoChoices[1][1] = firstLong;
        firstTwoChoices[1][2] = 1;
        choiceCount = 2;
    }

    long long bestPhotoTime = -1;
    for (int choice = 0; choice < choiceCount; choice++) {
        int firstTwo = firstTwoChoices[choice][0];
        int fixedComponent = firstTwoChoices[choice][1];
        int fixedBase = firstTwoChoices[choice][2];

        long long lastOneLimit = FULL_TURN + distanceTo[firstTwo] - minimumGap;
        int low = 0;
        int high = landmarkCount;
        while (low < high) {
            int middle = (low + high) / 2;
            if (distanceTo[middle] <= lastOneLimit) low = middle + 1;
            else high = middle;
        }
        int lastOneMaximum = low - 1;
```

The first lap-2 photo is forced by the first cluster with two or more landmarks. It is either that cluster's first or second landmark. `lastOneLimit` is the latest lap-1 angle whose hand-over still gives the flash time to reach it.

```c
        for (int component = 0; component < componentCount; component++) {
            int left = componentLeft[component];
            int right = componentRight[component];
            if (component == fixedComponent) {
                int colorAtRight = fixedBase;
                if (((right - left) & 1) != 0) colorAtRight = 3 - fixedBase;
                if (colorAtRight == 1) {
                    if (right > maximumLastOne) maximumLastOne = right;
                    if (right > left && right - 1 > maximumLastTwo) maximumLastTwo = right - 1;
                } else {
                    if (right > maximumLastTwo) maximumLastTwo = right;
                    if (right > left && right - 1 > maximumLastOne) maximumLastOne = right - 1;
                }
            } else if (component < fixedComponent) {
                if (right > maximumLastOne) maximumLastOne = right;
            } else if (right > lastOneMaximum) {
                if (right == left) {
                    if (right > maximumLastTwo) maximumLastTwo = right;
                } else {
                    if (right - 1 > lastOneMaximum) {
                        feasible = 0;
                        break;
                    }
                    if (right > maximumLastTwo) maximumLastTwo = right;
                }
            } else {
                if (right > maximumLastOne) maximumLastOne = right;
                if (right != left && right - 1 > maximumLastTwo) maximumLastTwo = right - 1;
            }
        }
```

Walks the clusters after the fixed one. A cluster ending past the hand-over limit must end on lap 2. Otherwise it ends on lap 1, and only its second-to-last landmark takes lap 2. The block tracks the latest lap-1 and lap-2 indices.

```c
        if (bestPhotoTime < 0) {
            printf("not possible\n");
        } else {
            printf("%lld\n", (bestPhotoTime + chargeTicks + 99) / 100);
        }
```

Prints the impossible marker or the single rounded total. The `+ 99` divides a centisecond total up to whole seconds.

## Complexity

**Time** — sorting is `O(n log n)`. Each start builds the distances, cuts the clusters, and orients them in `O(n)`, so all starts cost `O(n²)` per test case. With n ≤ 1000 that is one million steps.

**Space** — four arrays of n integers, `O(n)`.

| Phase | Cost |
|---|---|
| Sort angles | `O(n log n)` |
| One start | `O(n)` |
| All starts | `O(n²)` |
| Total per case | `O(n²)` time, `O(n)` space |

Big O for one test case: `O(n²)` time and `O(n)` space. The naive alternative tries every lap assignment, `2ⁿ` subsets, which is hopeless at n = 1000.

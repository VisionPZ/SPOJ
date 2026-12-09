# BROUL — Babylonian Roulette (SPOJ)

<https://www.spoj.com/problems/BROUL/>

## Problem

A Babylonian roulette wheel has six compartments labeled -1, -2, -3, 1, 2, 3. Each turn a player spins, wins the label value times the bet from the pot (or puts it back if the label is negative), and the turn moves to the next player. If the pot would go negative, the player takes only what is left. The game ends when the pot drops below the bet. Given three non-negative integers — the initial pot, the bet per turn, and the final pot — decide whether they could represent a legal day of play, and if so find the smallest number of players that could have produced that outcome. Input ends at `0 0 0`.

| Property | Value |
|---|---|
| Cases | unbounded until `0 0 0` |
| Input values | all less than 10^8; initial pot and bet at least 1 |
| Time limit | 0.305 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

### Sample

```
Input:
10000 1000 22000
24 13 2
5100 700 200
54 16 158
360 6 72
25 10 5
0 0 0

Output:
4
No accounting tablet
3
No accounting tablet
16
1
```

## Idea

The minimum number of players equals the fewest steps from the initial pot to the final pot where each step adds a multiple of the bet between -3 and 3. If the difference D = finalPot - initialPot is not divisible by the bet, the triplet is impossible. Otherwise count how many bet-sized units the pot changed, divide by three and round up — each player can change the pot by at most three bet-units in one spin, so the ceiling of (|D| / bet) / 3 is the fewest players that can deliver that total change. This is like walking a distance where each stride covers at most three units; the answer is the smallest number of strides.

## Why It Works

1. Every spin changes the pot by a multiple of the bet between -3·bet and +3·bet, and a capped win is still a whole number of bets. So D must divide evenly by bet.

2. A losing spin puts money into the pot even when the pot is smaller than the bet, so a small initial pot never rules a day out on its own.

3. When D is divisible by bet, the number of bet-units changed is |D| / bet. Each player moves at most three units, so the minimum number of players is the ceiling of that quotient divided by three.

### Worked example: 360 6 72

| Step | Value |
|---|---|
| Initial pot | 360 |
| Bet | 6 |
| Final pot | 72 |
| D | 72 - 360 = -288 |
| D / bet | -288 / 6 = -48 |
| |D / bet| | 48 |
| Ceil(48 / 3) | 16 |

All 16 players spin -3 each (multiplied by bet = -18 per turn). The pot drops by 16 · 18 = 288, from 360 to 72. The last spin leaves the pot at 72, which is 12·bet, above the threshold, so the game could continue but the record shows it ended.

## Code

```cpp
static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}
```
Read the entire input into one string. Eliminates per-line syscalls.

```cpp
static int64_t nextInt64(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  int64_t value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + static_cast<int64_t>(data[pos] - '0');
    pos++;
  }
  return value;
}
```
Hand digit scanner. Skips non-digit bytes, parses digits without allocating string copies. All values fit in 64-bit since inputs are below 10^8.

```cpp
    int64_t difference = finalPot - initialPot;
    if (difference % bet != 0) {
      outputBuffer += "No accounting tablet\n";
    } else {
      int64_t stepCount = difference / bet;
      if (stepCount < 0) stepCount = -stepCount;
      int64_t playerCount = (stepCount + 2) / 3;
      int textLength = snprintf(answerText, sizeof(answerText), "%lld\n",
                                static_cast<long long>(playerCount));
      outputBuffer.append(answerText, static_cast<size_t>(textLength));
    }
```
Core logic. A difference that is not a whole number of bets is the only rejection. Otherwise the units moved are |difference| / bet, and three units per player bound the count. Output is buffered and flushed in 128 KB blocks to limit syscall count.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(N) | O(N) |
| Process each case | O(1) | O(1) |
| Output | O(C) | O(flush block) |

Total: O(N + C) where N is input bytes and C is the number of test cases. Each case costs three integer operations and a snprintf. The naive approach would tokenize per value and write per line, adding syscall overhead that matters when C reaches 500 000. With block-buffered read and write the 3 s limit leaves ample room.
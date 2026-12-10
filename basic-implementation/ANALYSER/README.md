# ANALYSER — Program Analyser (SPOJ)

<https://www.spoj.com/problems/ANALYSER/>

## Problem

Interpret a small program until it ends or prove it never will. Sentences are `<level> <body>` with bodies `X+n`, `X?`, `GO level`, `IF X=n GO level` and `END`. Execution starts at the smallest level and normally continues at the next larger level; gotos and taken conditions jump by level. Variables start at 0, only grow, and fit in a signed 32-bit integer. Print the number of executed sentences, or -1 if the program never ends.

Input is one program terminated by EOF.

| item | bound |
|---|---|
| sentences | at most 100 |
| level | at most 3000, the maximum level is END |
| line length | at most 20 |
| judge limit | 0.1 s, 1536 MB, 50000 B source |

Sample:

```
10 A+1
20 IF A=5 GO 60
60 END
30 A+2
40 A?
50 GO 20
```

Output:

```
11
```

## Idea

Simulate until a sentence repeats; that marks a cycle. Measure one full cycle: how much each variable grows and which conditions it contains with their current values. The cycle repeats identically until some condition changes its outcome. A condition `X=c` at value v with per-cycle growth d changes after `ceil((c-v)/d)` cycles when `c-v` is a multiple of d, or after the next cycle when `v = c`. Jump the simulation forward by that many cycles at once, then repeat. If no condition can ever change, the program loops forever.

## Why It Works

1. Between two visits to a sentence the control flow repeats exactly, so one cycle's increments and conditions summarize every future repetition.
2. A variable only grows, so a condition with `v > c` is false forever and one with `v = c` becomes false after one more cycle.
3. If `(c-v) % d == 0`, the variable hits c exactly after `(c-v)/d` cycles and the jump is taken; otherwise it passes c and never fires again.
4. The smallest such number of cycles is the first moment any branch can change, so skipping exactly that many cycles is safe.
5. Every skip changes some branch outcome, and each branch can change at most twice, so the process terminates with either END or a cycle where nothing can change, which is -1.
6. Values and times stay exact in 64 bits.

| term | meaning |
|---|---|
| cycle | path from a repeated sentence back to itself |
| `increment[var]` | total growth of a variable per cycle |
| `conditionValue` | variable value at a condition inside the cycle |
| `skip` | cycles jumped in one step |

## Code

**Measuring one cycle.** Increments and conditions are collected while walking the cycle once.

```cpp
    long long increment[26] = {};
    std::vector<int> conditionVariable;
    std::vector<long long> conditionTarget;
    std::vector<long long> conditionValue;
    long long cycleLength = 0;
    do {
      const Instruction &instruction = program[state.position];
      if (instruction.type == addition) increment[instruction.variable] += instruction.value;
      if (instruction.type == condition) {
        conditionVariable.push_back(instruction.variable);
        conditionTarget.push_back(instruction.value);
        conditionValue.push_back(state.variables[instruction.variable]);
      }
      advance(state);
      cycleLength++;
    } while (state.position != cycleStart.position);
    state = cycleStart;
```

**Skipping ahead.** The first branch whose outcome can change decides the jump, and no such branch means an infinite loop.

```cpp
    const long long never = 1LL << 62;
    long long skip = never;
    for (std::size_t index = 0; index < conditionVariable.size(); index++) {
      const int variable = conditionVariable[index];
      const long long target = conditionTarget[index];
      const long long current = conditionValue[index];
      const long long step = increment[variable];
      if (step == 0 || current > target) continue;
      if (current == target) {
        skip = 1;
        break;
      }
      if ((target - current) % step == 0) {
        skip = std::min(skip, (target - current) / step);
      }
    }
    if (skip == never) return -1;
    state.time += skip * cycleLength;
    for (int index = 0; index < 26; index++) {
      state.variables[index] += increment[index] * skip;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one simulated sentence | O(1) | O(1) |
| one acceleration round | O(cycle length) | O(conditions) |
| whole analysis | O(rounds times sentences) | O(sentences) |

| measure | Big O |
|---|---|
| time | O(S^2) per program, S sentences, since at most 2S rounds run |
| space | O(S) |

Each round costs at most O(S) simulation steps, and there are at most twice as many rounds as branch sentences.

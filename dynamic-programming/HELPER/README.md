# HELPER — HELPER (SPOJ)

Problem URL: https://www.spoj.com/problems/HELPER/

## Problem

Valera can solve problems for a fixed list of exam subjects during a `k`-day exam period. Each day blocks four fixed segments for sleep, breakfast, lunch, and dinner, leaving the remaining minutes for work. Given each student's subject, exam time, and payment, find a non-overlapping schedule that maximizes total profit.

The first line holds integers `m`, `n`, and `k`. The next `m` lines list distinct subject names, followed by a line of `m` solve durations in minutes. Four lines follow with inclusive busy segments `H1:M1-H2:M2` for sleep, breakfast, lunch, and dinner. The last `n` lines describe students as `subject day HH:MM pay`.

Output the maximum profit on line 1 and the solved count `p` on line 2. Then print `p` chronological lines of `studentIndex startDay HH:MM endDay HH:MM`. A student pays only if the task finishes strictly before the exam starts.

The table below lists the input bounds and judge limits.

| Item | Constraint or limit |
| --- | --- |
| Subjects `m` | `1 <= m <= 100` |
| Students `n` | `1 <= n <= 100` |
| Exam days `k` | `1 <= k <= 30` |
| Subject name length | `1` to `32` lowercase letters |
| Solve duration `t_i` | `1 <= t_i <= 1000` minutes |
| Payment `c_i` | `0 <= c_i <= 10^6` integer |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Across all `30` days, there are at most `43200` clock minutes in the schedule.

Sample input:

```text
3 3 4
calculus
algebra
history
58 23 15
00:00-08:15
08:20-08:35
09:30-10:25
19:00-19:45
calculus 1 09:36 100
english 4 21:15 5000
history 1 19:50 50
```

Sample output:

```text
150
2
1 1 08:16 1 09:29
3 1 10:26 1 10:40
```

## Idea

Imagine removing every sleep and meal block from the calendar and taping the remaining free minutes into one continuous strip. On that strip, every valid problem becomes a simple block of length `duration` that must end by a fixed position `deadline`.

Sort the valid students by deadline ascending, then run a 0/1 knapsack dynamic program (DP) over total working minutes used. Each student costs `O(T)` work, where `T` is at most the total free minutes across `k` days. Trying all subsets directly checks `2^n` schedules, which explodes for `n = 100`.

This strip trick turns broken multi-day clock times into one flat deadline-knapsack problem.

## Why It Works

1. Every busy segment repeats identically on every day, so the daily free minutes form a single sorted array `freePerDay` of length `freePerDayCount`.
2. Let `freePrefix[minute]` count free minutes strictly before `minute` inside one day.
3. For an exam on day `d` at minute `minute`, exactly `(d - 1) * freePerDayCount + freePrefix[minute]` free minutes end strictly before the exam.
4. Unknown subjects, zero-pay students, and tasks with `duration > deadline` cannot improve profit and are dropped up front.
5. By an exchange argument (swapping two adjacent tasks out of deadline order), any feasible subset can run in non-decreasing deadline order with zero idle gaps.
6. A DP state `dpTable[time]` tracks the best profit achievable when chosen tasks finish at working minute `time`, with `-1` marking unreachable totals.
7. Scanning `prevTime` downward ensures each task is used at most once per schedule.
8. Recording choices in `takeTable` lets us walk backward from `bestTime` and recover the exact chronological order.

The table below lists each formula used to map between clock time and strip index.

| Term | Formula |
| --- | --- |
| Task deadline | `(examDay - 1) * freePerDayCount + freePrefix[examMinute]` |
| State cap `maxCapacity` | `min(totalDuration, maxDeadline)` |
| Start day and minute | `(startIdx div freePerDayCount) + 1`, `freePerDay[startIdx mod freePerDayCount]` |
| End day and minute | `(endIdx div freePerDayCount) + 1`, `freePerDay[endIdx mod freePerDayCount]` |

These four formulas avoid any per-minute calendar simulation during the DP.

On the first sample, `freePerDayCount = 826` after blocking sleep and meals. The table below traces the students on the compressed work strip.

| Student | Subject | Duration | Exam time | Strip deadline | Pay | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `calculus` | `58` | day 1 `09:36` | `58` | `100` | kept, work `0..57` (`1 08:16` to `1 09:29`) |
| 2 | `english` | none | day 4 `21:15` | `3139` | `5000` | dropped, subject missing |
| 3 | `history` | `15` | day 1 `19:50` | `576` | `50` | kept, work `58..72` (`1 10:26` to `1 10:40`) |

Packing students 1 and 3 back-to-back yields profit `150` across `2` tasks, matching the sample output exactly.

## Code

The snippet below builds the daily free-minute table and prefix counts in `O(1440)` time.

```nim
  var freePerDayCount = 0
  for minute in 0 ..< MinutesPerDay:
    freePrefix[minute] = freePerDayCount
    if not isBusyMinute[minute]:
      freePerDay[freePerDayCount] = minute
      inc freePerDayCount
  freePrefix[MinutesPerDay] = freePerDayCount
```

Storing `freePrefix[minute]` before incrementing guarantees strict inequality against the exam start minute.

The next snippet sorts valid tasks by deadline ascending and breaks ties by original student index.

```nim
proc sortTasks(taskCount: int) =
  for idx in 1 ..< taskCount:
    let current = tasks[idx]
    var shift = idx
    while shift > 0 and (tasks[shift - 1].deadline > current.deadline or
        (tasks[shift - 1].deadline == current.deadline and tasks[shift - 1].studentIndex > current.studentIndex)):
      tasks[shift] = tasks[shift - 1]
      dec shift
    tasks[shift] = current
```

Insertion sort takes `O(n^2)` time, which is tiny for `n <= 100` and needs no extra imports.

The DP loop below scans `prevTime` downward up to the tighter of `runningLimit` and `deadline - duration`.

```nim
  for taskIdx in 0 ..< taskCount:
    let duration = tasks[taskIdx].duration
    let profit = tasks[taskIdx].profit
    let maxFinish = if tasks[taskIdx].deadline < maxCapacity: tasks[taskIdx].deadline else: maxCapacity
    var maxStart = maxFinish - duration
    if runningLimit < maxStart:
      maxStart = runningLimit
    let rowOffset = taskIdx * stride
    var prevTime = maxStart
    while prevTime >= 0:
      let baseProfit = dpTable[prevTime]
      if baseProfit >= 0'i64:
        let nextTime = prevTime + duration
        let candProfit = baseProfit + profit
        if candProfit > dpTable[nextTime]:
          dpTable[nextTime] = candProfit
          takeTable[rowOffset + nextTime] = 1'u8
      dec prevTime
    runningLimit += duration
    if runningLimit > maxCapacity:
      runningLimit = maxCapacity
```

Checking `baseProfit >= 0'i64` blocks transitions from unreachable totals so every chosen subset sums to `bestTime`. Strict `>` prefers keeping earlier states on equal profit.

The reconstruction block walks `takeTable` backward and prints each selected task in chronological order.

```nim
  var chosenCount = 0
  var remTime = bestTime
  var backIdx = taskCount - 1
  while backIdx >= 0:
    if takeTable[backIdx * stride + remTime] != 0'u8:
      chosenOrder[chosenCount] = backIdx
      inc chosenCount
      remTime -= tasks[backIdx].duration
    dec backIdx

  appendInt64(bestProfit)
  appendByte('\n')
  appendInt64(int64(chosenCount))
  appendByte('\n')

  var workCursor = 0
  var orderPos = chosenCount - 1
  while orderPos >= 0:
    let item = tasks[chosenOrder[orderPos]]
    let startIdx = workCursor
    let endIdx = workCursor + item.duration - 1
    workCursor += item.duration
    let startDay = (startIdx div freePerDayCount) + 1
    let startMinute = freePerDay[startIdx mod freePerDayCount]
    let endDay = (endIdx div freePerDayCount) + 1
    let endMinute = freePerDay[endIdx mod freePerDayCount]
    appendScheduleLine(item.studentIndex, startDay, startMinute, endDay, endMinute)
    dec orderPos
```

Guarding `taskCount == 0 or freePerDayCount == 0` earlier prevents division by zero when a day has no free minutes.

## Complexity

Let `M` be `1440` minutes per day, `L` be the max subject name length (`32`), and `T = min(sum(duration), k * freePerDayCount) <= 43080`. The table below summarizes the cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Build free-minute strip | `O(M)` | `O(M)` |
| Parse and match students | `O(n * m * L)` | `O(m * L + n)` |
| Sort tasks by deadline | `O(n^2)` | `O(n)` |
| 0/1 deadline DP | `O(n * T)` | `O(n * T)` bytes |
| Reconstruct and print | `O(n)` | `O(n)` |
| Total | `O(n * T + n * m * L)` | `O(n * T)` |

The DP dominates at most `100 * 43080 = 4.3 * 10^6` iterations and `4.3 MB` of memory, while brute-force enumeration takes `O(n * 2^n)`.

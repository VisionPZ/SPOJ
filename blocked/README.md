# Blocked problems (11)

These problems are kept for reference only. Do not modify or submit them again. The local kits for RF01C, RG10_2, RETO1 and BYU15W_4 pass their harnesses; the rest are statement-only stubs.

| Code | Why it is blocked | Submission |
|---|---|---|
| BYU15W_4 | Numerical precision barrier: 1 accepted submission in 10 years against 75 wrong answers; the best local approximation is within about 1e-5 of a converged exact DP but the judge still rejects it; 5 submissions rejected | 36141820 (wrong answer) |
| RF01C | Broken judge data: 0 of 42 users accepted globally; 8-line sample has only 4 output lines; author never clarified the accented-letter rule | 36114937 (wrong answer) |
| RETO1 | Judge data appears broken: 1 accepted submission in 322 ever; a SPOJ forum regular concluded the test data or judge solution is wrong; the level-2 suite passes locally and 5 submissions were rejected | 36136634 (wrong answer) |
| RG10_2 | No languages enabled on SPOJ; submit returns `Wrong problem code!` | none |
| RF114 | Statement has literal placeholder Input/Output/Example; 0 accepts | none |
| HSTRYGV | Empty statement; no languages enabled | none |
| HSTRYIST | Empty statement; no languages enabled | none |
| LOVE_STORY | Empty statement; no languages enabled | none |
| MUJDLT | Empty statement; no languages enabled | none |
| MUJDOLT | Empty statement; no languages enabled | none |
| SAWAE | Empty statement; no languages enabled | none |

RF01C probes 36114927, 36114929, 36114930, 36114934, 36114936 and 36114937 all returned wrong answer across C++03 and Python 3.12, covering every interpretation consistent with the four documented sample outputs.

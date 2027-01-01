# Written before any new pattern was searched (2026-12-29T16:28:15Z)
Only 2-6-14-8 and 2-6-10-12 had been measured before this (plus an early control landing on odd bits).
Explanation being tested: the carry can only jump a block of W bits once that block's summary (group G/P) is ready, and building it takes
ceil(log2 W) steps. steps = start at 1; for each jump, steps = max(steps, ceil(log2 W)) + 1.
P1. Patterns with 6 steps or fewer all land near each other in MOSFETs at the 3.6 ns target. The exact jump points do not matter much.
P2. More steps cost more MOSFETs (the tool must enlarge gates to make up time) or miss the speed target.
P3. The same four jumps in a bad order (12-10-6-2) are worse than in a growing order (2-6-10-12).
P4. With 6 steps, five jumps (such as 2-4-8-8-8) need no more MOSFETs than four, because the blocks are smaller.
P5. Two or three jumps cost more, because very wide blocks need more merge gates.
Pattern list with steps: 
5 4 2-4-8-16 0,2,6,14,30
6 2 14-16 0,14,30
6 2 8-22 0,8,30
6 3 2-12-16 0,2,14,30
6 3 4-10-16 0,4,14,30
6 3 6-10-14 0,6,16,30
6 3 6-12-12 0,6,18,30
6 4 2-4-10-14 0,2,6,16,30
6 4 2-6-10-12 0,2,8,18,30
6 4 2-6-14-8 0,2,8,22,30
6 4 2-8-12-8 0,2,10,22,30
6 4 4-6-10-10 0,4,10,20,30
6 4 4-8-8-10 0,4,12,20,30
6 5 2-2-6-10-10 0,2,4,10,20,30
6 5 2-4-6-10-8 0,2,6,12,22,30
6 5 2-4-6-8-10 0,2,6,12,20,30
6 5 2-4-8-12-4 0,2,6,14,26,30
6 5 2-4-8-8-8 0,2,6,14,22,30
7 3 10-10-10 0,10,20,30
7 4 2-10-10-8 0,2,12,22,30
7 4 2-12-10-6 0,2,14,24,30
7 4 6-2-12-10 0,6,8,20,30
7 4 6-6-8-10 0,6,12,20,30
7 4 8-14-6-2 0,8,22,28,30
7 4 8-8-8-6 0,8,16,24,30
7 6 2-2-4-6-8-8 0,2,4,8,14,22,30
7 6 2-4-4-6-6-8 0,2,6,10,16,22,30
7 6 2-4-6-6-6-6 0,2,6,12,18,24,30
8 4 10-2-12-6 0,10,12,24,30
8 4 12-10-6-2 0,12,22,28,30
8 4 12-2-6-10 0,12,14,20,30
8 4 16-8-4-2 0,16,24,28,30
8 5 6-6-6-6-6 0,6,12,18,24,30
9 5 10-8-6-4-2 0,10,18,24,28,30
9 8 2-2-2-4-4-4-6-6 0,2,4,6,10,14,18,24,30
9 8 2-4-4-4-4-4-4-4 0,2,6,10,14,18,22,26,30

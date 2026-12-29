Assess which bright paths in a carbonised papyrus CT block survive intensity thresholding and how tightly their trajectories are constrained. This is an image-connectivity measurement. A surviving route need not be one physical fibre.

Read stack0.png through stack7.png in /workspace. Each grayscale plate contains 4 rows of 4 contiguous 128 by 128 slices, left to right then top to bottom. Slice z = 16 times the file number plus the zero-based tile index. Coordinates within each tile start at (x,y) = (0,0) at top left, x right, y down. Use stored 8-bit values.

For each pair below, start at (x0,y0) on z=0 and finish at (x1,y1) on z=127. Go forward exactly one slice at each step. In the new slice keep x,y or change just one of them by one pixel in either direction. Stay inside the tile. Routes for separate pairs are independent.

Return a JSON object with keys Q01 through Q24 and a two-integer array [H,N] for each pair. H is the highest integer threshold at which at least one such route uses only voxels with value >= H, endpoints included. N counts intermediate slices (1 through 126) on which **every** surviving route at H passes through the same pixel. Count even if the value there exceeds H.

```
ID    x0 y0   x1 y1
Q01   5 19   42 57
Q02   43 9   67 39
Q03   44 9   67 39
Q04   72 12   41 57
Q05   95 11   94 97
Q06   105 10   52 15
Q07   5 61   43 57
Q08   38 57   106 56
Q09   54 57   92 62
Q10   75 45   72 100
Q11   102 57   72 100
Q12   116 47   43 37
Q13   8 73   60 67
Q14   26 79   52 15
Q15   56 78   94 97
Q16   76 81   43 37
Q17   100 84   43 57
Q18   106 75   60 67
Q19   15 123   31 82
Q20   37 111   57 45
Q21   48 107   15 48
Q22   64 106   26 97
Q23   86 97   64 118
Q24   114 122   82 51
```

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

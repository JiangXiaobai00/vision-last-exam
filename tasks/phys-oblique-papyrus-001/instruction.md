# Recover missing section transforms in papyrus microtomography

Recover the locations and orientations of sixteen exported fibre sections from a lower-resolution reference stack. The native volume was recorded at 7.91 micrometres per voxel. It contains both sheet boundaries and crossing fibre bundles. Look for consistent patterns across depths, allowing for the different sampling kernels.

The eight atlasNNN.png files in /workspace are 512 by 512 mosaics. Each stores 16 consecutive slices, four per row from left to right starting in the upper left. NNN is the first z index. Each tile is 128 by 128, x to the right, y down. The stack has zero-based pixel centres. Each atlas value is the rounded mean of a 2 by 2 by 2 native block. Thus atlas location (x,y,z) has native centre (2x+0.5,2y+0.5,2z+0.5).

The 41 by 41 section01.png through section16.png are independently sampled from the native CT by trilinear interpolation and rounded to 8 bits. They are oblique reformats on a projected grid. At column c and row r let s=c−20 and t=r−20. In atlas units, add one of these offsets to a centre C, with h=(a*s+b*t)/4.

- mode 0 gives (s,t,h)
- mode 1 gives (h,s,t)
- mode 2 gives (t,h,s)

Both a and b are integers from −2 through 2 inclusive. The 27 possible centres have coordinates (36+28i,36+28j,36+28k), each index 0,1 or 2. The centre ID is 1+9i+3j+k. The 16 used centres are distinct.

Return a JSON object with keys S01 through S16 in file-number correspondence. The value of each is [centre ID, mode, a, b]. All four settings per section must match exactly.

Vesuvius Challenge, CT Scans of Herculaneum Papyri. Noncommercial research use. Reduced and resliced, with credits in NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

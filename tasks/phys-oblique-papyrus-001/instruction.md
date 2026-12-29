# Recover missing section transforms in papyrus microtomography

Recover the locations and orientations of sixteen exported fibre sections from a lower-resolution reference stack. The native volume was recorded at 7.91 micrometres per voxel. It contains both sheet boundaries and crossing fibre bundles. Look for consistent patterns across depths, allowing for the different sampling kernels.

The eight atlasNNN.png files in /workspace are 512 by 512 mosaics. Each stores 16 consecutive slices, four per row from left to right starting in the upper left. NNN is the first z index. Each tile is 128 by 128, x to the right, y down. The stack has zero-based pixel centres. Each atlas value is the rounded mean of a 2 by 2 by 2 native block. Thus atlas location (x,y,z) has native centre (2x+0.5,2y+0.5,2z+0.5).

Each sectionNN.png is a 41 by 41 plane sampled by trilinear interpolation in the native volume at one atlas unit per pixel along each in-plane axis. Its pose record has been lost. Restore the 3D positions of the pixels (column,row) = (4,4), (36,4) and (20,36), in this order.

The table gives approximate centre coordinates in atlas units and a nominal frame. The centre is pixel (20,20), displaced by at most six atlas units along each global axis from this record. Frames 0, 1 and 2 have column, row and normal directions (x,y,z), (y,z,x) and (z,x,y) respectively. The true frame is the nominal frame matrix multiplied on the right by Rz(gamma) Ry(beta) Rx(alpha), with standard right-handed rotations for column vectors. Each angle is continuous between -18 and +18 degrees. Use zero-based pixel centres. No reflections were applied.

    ID x y z frame
    S01 60 47 62 0
    S02 80 46 82 1
    S03 70 48 44 2
    S04 49 50 69 0
    S05 68 43 72 1
    S06 58 68 63 2
    S07 74 60 74 0
    S08 74 83 85 1
    S09 65 63 46 2
    S10 54 47 78 0
    S11 46 47 73 1
    S12 51 57 77 2
    S13 43 63 47 0
    S14 63 71 61 1
    S15 44 43 73 2
    S16 71 58 73 0

Return one JSON object with keys S01 through S16. Each value is a list of three integer [x,y,z] triples in atlas coordinates from 0 through 127 inclusive. The Euclidean distance to each recorded position rounded to the nearest voxel must be at most 2 atlas voxels, inclusive. All 48 points must pass.

Vesuvius Challenge, CT Scans of Herculaneum Papyri. Noncommercial research use. Reduced and resliced, with credits in NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

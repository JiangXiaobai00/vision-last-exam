# Trace individual strands in a carbonised scroll

Each marker lies near the centre of one papyrus fibre in the middle of a CT block. Follow that same strand in both directions. Locate its centre where it crosses each survey plane, including where neighbouring sheets touch. The target is the physical strand, not a path of maximum brightness.

The 32 /workspace/ct_NNN.png plates store eight consecutive 256 by 256 axial slices each, in two rows of four, left to right then down. NNN is the first z index. Within a slice x increases to the right and y down. Coordinates are zero-based voxel centres, pitch 7.91 micrometres.

For an X marker, t=x and u=z. For a Z marker, t=z and u=x. All markers give (u,y) at t=128. Return one JSON object keyed by marker ID. Each value is a list of six [u,y] integer pairs for t = 32, 64, 96, 160, 192, 224, in that order. Each coordinate must be from 0 through 255. Each pair must be within 8 voxels Euclidean distance, inclusive, of the rounded manual centreline crossing. Every pair must pass.

    ID     axis   u   y
    F01    X     92  17
    F02    X    100 146
    F03    X    120 123
    F04    X    160  47
    F05    X    172 134
    F06    X    176  74
    F07    X    208 197
    F08    X    212  32
    F09    Z     12 146
    F10    Z     40 250
    F11    Z     80 102
    F12    Z    132 230
    F13    Z    136 170
    F14    Z    180  58

CT adapted from the Vesuvius Challenge, CC BY-NC 4.0. Noncommercial research only.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

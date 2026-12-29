# Oblique access to a Devonian shark cranial reconstruction

Given individual depth maps of 11 segmented structures in their original registration, determine which structures a thin virtual probe encounters first. Include internal casts. A cast represents a reconstructed space and does not necessarily represent mineralised bone. Count each structure once, at its first intersection, even if it is re-entered later.

All PNGs in /workspace are 544 columns by 1152 rows with 16-bit integer values. Load without conversion to 8-bit. Each partNNL.png and partNNH.png pair gives the smallest and largest x at which that part intersects a line in the x direction at the given row and column. Divide nonzero values by 32 for depth in reconstruction units. Zero means no surface. Rows and columns start at zero with integer pixel centres. One pixel is one reconstruction unit. All maps share the same axes. Parts may be hollow or have multiple components.

Each probe travels in a straight line at the indicated row. Its start and end are given as pairs (depth x, column). Ignore locations outside the image. Recover the first three distinct part IDs in order from start to end. For these tracks the first three distinct encounters are unchanged if the full mesh is replaced by closed depth envelopes sampled at the nearest column. At half-integer columns use ties to even. No surface identities are implied by file order.

    ID     row    x0     c0     x1     c1
    T01    671    280    516   1000    192
    T02    104    280    532   1000    208
    T03    872    280    514   1000    190
    T04    862    280    373   1000     49
    T05    641    280    169   1000    385
    T06    914    280    211   1000    427
    T07    373    280    204   1000    420
    T08    776    280    121   1000    337
    T09    717    280    360   1000    144
    T10    711    280    467   1000    251
    T11    793    280    406   1000    190
    T12    408    280    387   1000    171
    T13    983    280    196   1000    520
    T14    266    280     30   1000    354
    T15    740    280     18   1000    342
    T16    192    280     85   1000    409
    T17    608   1000    188    280    512
    T18    680   1000    141    280    465
    T19    495   1000    200    280    524
    T20   1017   1000    123    280    447
    T21    873   1000    371    280    155
    T22    149   1000    473    280    257
    T23    924   1000    356    280    140
    T24    326   1000    428    280    212
    T25    102   1000    204    280    420
    T26    430   1000    216    280    432
    T27    490   1000    209    280    425
    T28    487   1000    129    280    345
    T29    335   1000    526    280    202
    T30    347   1000    390    280     66
    T31    558   1000    524    280    200
    T32    833   1000    468    280    144

Save one JSON object keyed by the probe IDs above. Each value must be a list of the first three distinct integer IDs in order, from 1 to 11. All lists must be exact.

Data adapted from Klug et al., Phoebodus, Zenodo, CC BY 4.0. See NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

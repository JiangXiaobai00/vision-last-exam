# Oblique access to a Devonian shark cranial reconstruction

Given individual depth maps of 11 segmented structures in their original registration, determine which structures a thin virtual probe encounters first. Include internal casts. A cast represents a reconstructed space and does not necessarily represent mineralised bone. Count each structure once, at its first intersection, even if it is re-entered later.

All PNGs in /workspace are 544 columns by 1152 rows with 16-bit integer values. Load without conversion to 8-bit. Each partNNL.png and partNNH.png pair gives the smallest and largest x at which that part intersects a line in the x direction at the given row and column. Divide nonzero values by 32 for depth in reconstruction units. Zero means no surface. Rows and columns start at zero with integer pixel centres. One pixel is one reconstruction unit. All maps share the same axes. Parts may be hollow or have multiple components.

Each probe has a fixed row r. At depth x its continuous column is c + slope * (x − 640). Traverse x from 280 to 1000 for direction + and from 1000 to 280 for direction −. Recover the first three distinct part IDs in encounter order. These probes have at least three hits. For the selected paths the first three IDs agree between the original mesh surfaces and the approximation that fills the depth interval of each part at the nearest column. With that approximation you may step by 0.25 in x and round the column to nearest with ties to even.

    ID    r    c    slope  direction
    T01   671  354  -0.45  +
    T02   104  370  -0.45  +
    T03   872  352  -0.45  +
    T04   862  211  -0.45  +
    T05   641  277  +0.30  +
    T06   914  319  +0.30  +
    T07   373  312  +0.30  +
    T08   776  229  +0.30  +
    T09   717  252  -0.30  +
    T10   711  359  -0.30  +
    T11   793  298  -0.30  +
    T12   408  279  -0.30  +
    T13   983  358  +0.45  +
    T14   266  192  +0.45  +
    T15   740  180  +0.45  +
    T16   192  247  +0.45  +
    T17   608  350  -0.45  -
    T18   680  303  -0.45  -
    T19   495  362  -0.45  -
    T20   1017  285  -0.45  -
    T21   873  263  +0.30  -
    T22   149  365  +0.30  -
    T23   924  248  +0.30  -
    T24   326  320  +0.30  -
    T25   102  312  -0.30  -
    T26   430  324  -0.30  -
    T27   490  317  -0.30  -
    T28   487  237  -0.30  -
    T29   335  364  +0.45  -
    T30   347  228  +0.45  -
    T31   558  362  +0.45  -
    T32   833  306  +0.45  -

Save one JSON object keyed by the probe IDs above. Each value must be a list of the first three distinct integer IDs in order, from 1 to 11. All lists must be exact.

Data adapted from Klug et al., Phoebodus, Zenodo, CC BY 4.0. See NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

# Tracing and checking the crossings

## Reading the volume

Split each plate into eight 256 × 256 tiles, four per row. Stack them in
increasing z order. For an X marker, hold x fixed and view the z,y section.
For a Z marker, hold z fixed and view x,y. Mark the indicated position in
section 128. Start with a short run of neighbouring slices on each side.

Follow the centre of the same bundle of material in both directions. Compare
successive transverse views with a longitudinal view through the last few
centres. At a fold, inspect both edges of the band before and after the
contact. Trace the continuation back through the contact to check whether
it returns to the marked strand. Local brightness alone can be misleading.
In particular, inspect F10 through the fold between sections 160 and 224.
Read off (u,y) at each named plane in the order given in the prompt.

## Reproducing the reference

The source is the Vesuvius Challenge manual WEBKNOSSOS fibre survey for
PHerc. 172. The input plates reproduce the 256³ image block, with origin
(3997,1497,3997) in source (x,y,z) coordinates. Candidate markers came from
local intensity peaks on the central slice neighbourhood. The manual survey
was used to select distinct strands with coverage across the requested
planes and separation from other recorded strands. Selection preceded the
model evaluation.

For an edge from p to q straddling plane t with normal axis a, compute
p + (q − p) × (t − p[a]) / (q[a] − p[a]). Use the transverse coordinates
specified in the prompt and round to the nearest integer, ties to even.
The verifier checks the squared Euclidean distance against 64, inclusively.

For an independent source check, obtain the original
`fibers_s5_03997z_01497y_03997x_256_v00.nml` from the data provider under
the terms in NOTICE. Run the following from the task root with Python,
NumPy and Pillow. The file is unnecessary for solving or grading the task.

    python3 authoring/verify_reference.py /path/to/fibers_s5_03997z_01497y_03997x_256_v00.nml

The check rebuilds the image volume and associates each marker with the
nearest recorded trace in the central plane. It then reproduces all 84
intersections before comparing them with the stored reference. The oracle
replays the reference for verifier testing.

## Tolerance

The eight-voxel allowance (63.28 μm) combines a marker selection limit of
3.5 voxels, a local displacement limit of 3.25 voxels over ±2 slices, and
at most √0.5 voxels of rounding. Observed maxima were 2.36, 3.00 and 0.71
voxels, respectively. The nearest other recorded centreline at a scoring
plane was at least 19.26 voxels from the rounded target there. The allowance
is an operational grading choice. It does not estimate inter-annotator
variance or guarantee separation from unlabelled material.

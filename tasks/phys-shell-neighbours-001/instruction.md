# Reunite two surveys of a Jurassic ammonite

A reconstructed ammonite has 32 separately segmented shell fragments. Two projection surveys of those same fragments lost their correspondence. For each fragment in survey A, find its counterpart in B and its two closest other fragments by 3D Euclidean distance between surface-area centroids. Proximity does not imply a physical join.

The /workspace/A01.png through A32.png and B01.png through B32.png files are 256 by 256 orthographic images on the same scale. Each file shows one fragment. Every fragment occurs once in each survey. In both detectors the common 3D origin projects to (127.5,127.5) with zero-based integer pixel centres. For a point (x,y,z) in detector units, the offsets in column and row from that origin are

- A: (x, y)
- B: ((x+z)/sqrt(2), (x+2*y-z)/sqrt(6))

Each surface triangle contributes its entire area at its projected centroid, distributed bilinearly over adjacent pixel centres. Hidden surfaces contribute too. Each image has its own positive gain. The 16-bit intensity is proportional to the square root of accumulated area, rounded to the nearest integer.

Return one JSON object with keys F01 through F32 indexed by the A file numbers. Each value is a list of three integers [B counterpart, nearest A neighbour, second nearest A neighbour]. Indices are 1 through 32. Exclude the fragment itself from its neighbours. Use unrounded 3D distances. All entries must match exactly.

Adapted from Cherns et al., CC BY 4.0. See NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

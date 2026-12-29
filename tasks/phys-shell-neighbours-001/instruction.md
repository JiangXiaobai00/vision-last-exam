# Recover the spatial neighbourhood of shell debris

A Jurassic ammonite scan contains 32 separately segmented shell fragments. Determine each fragment's two closest other fragments by straight-line distance between 3D surface-area centroids. Use the surface distribution, including hidden surfaces. This measures spatial proximity in the scan and does not imply a physical join.

Files F01.png through F32.png in /workspace share the same isotropic grid and origin. Each holds two adjacent 256 by 256 grayscale panels. Left shows x to the right and y down. Right shows x to the right and z down. Pixel centres in each panel start at (0,0) in its upper left. Each surface triangle contributed its area at its projected centroid, split bilinearly between neighbouring pixel centres. Stored intensities are 16-bit values proportional to the square root of accumulated area, rounded to the nearest integer. Each panel has its own gain. Use the original samples. Both x estimates measure the same coordinate and can be averaged. Quantisation preserves the requested ordering.

Return one JSON object with keys F01 through F32. Under each key give [nearest, second_nearest] in that order as integer file indices from 1 through 32, excluding the fragment itself. Use the full 3D distances without rounding. All entries must be correct.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

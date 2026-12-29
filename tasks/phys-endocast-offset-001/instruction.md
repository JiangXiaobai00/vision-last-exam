# Asymmetric contour distances in a dinosaur braincase

Measure how far the inner-ear contour extends from the endocranial cast and vice versa in co-registered sections from the same reconstructed fossil. Report both directions because one small contour may lie close to a tiny part of a much larger structure. Distances are in the reconstruction coordinate system and refer only to geometry in the section.

Each /workspace/C01.png through C24.png is an 8-bit monochrome projection record of one section. The first 360 rows describe the inner ear, the last 360 the endocranial cast. They share a coordinate frame. Use all components of the contour lines, with no filling or extrapolation. The contours lie in a square of side 24 reconstruction units centred at the origin, x right and y down.

Within each block row j = 0,...,359 has detector axis at angle a = j/2 degrees clockwise from x. A line element at (x,y) deposits its length at column 415.5 + 24(x cos(a) + y sin(a)), split linearly between adjacent pixel centres. Column indices start at zero. Segments are sampled at midpoints of subdivisions no longer than 0.015 units. Each block is scaled separately. The stored value is 255 times the square root of accumulated length divided by the square root of the block maximum, rounded to the nearest integer.

For each point on the first contour find the shortest straight-line distance in the plane to any point of the other contour. Take the maximum of these shortest distances over the first contour. Repeat with roles reversed. Encode each value d in reconstruction units by the nearest integer to 2*d, i.e. the number of half units. The underlying contour measurements are more than 0.06 units from rounding boundaries.

Output one JSON object with one key per plate using its stem, with a list of two integers [ear to endocranial cast, endocranial cast to ear]. All entries must match exactly.

Adapted from Yu and Xu, Sinovenator changii, IVPP V20378. CC0.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

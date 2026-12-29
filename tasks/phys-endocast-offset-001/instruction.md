# Asymmetric contour distances in a dinosaur braincase

Measure how far the inner-ear contour extends from the endocranial cast and vice versa in co-registered sections from the same reconstructed fossil. Report both directions because one small contour may lie close to a tiny part of a much larger structure. Distances are in the reconstruction coordinate system and refer only to geometry in the section.

The /workspace plates C01.png through C24.png are 768 by 768 orthographic sections sampled at 32 pixels per reconstruction unit in both directions. The red channel shows the inner-ear surface intersections and the green channel the endocranial surface intersections. Use both channels independently even at overlaps. Ignore blue. The drawn lines are antialiased, with intensity above 100 a suitable centreline approximation. Include every component. Measure contour to contour, with no filling, no anatomical extrapolation and no distance between different plates.

For each point on the first contour find the shortest straight-line distance in the plane to any point of the other contour. Take the maximum of these shortest distances over the first contour. Repeat with roles reversed. Encode each value d in reconstruction units by the nearest integer to 2*d, i.e. the number of half units. The underlying contour measurements are more than 0.06 units from rounding boundaries.

Output one JSON object with one key per plate using its stem, with a list of two integers [ear to endocranial cast, endocranial cast to ear]. All entries must match exactly.

Adapted from Yu and Xu, Sinovenator changii, IVPP V20378. CC0.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

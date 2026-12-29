# Bending anisotropy in a restored dinosaur claw

Estimate the weakest geometric bending axis and anisotropy at 28 sections of the same published claw model. Assume a uniform solid occupying the entire bounded interior. These are geometric comparisons of a digital restoration, not measurements of the mechanical properties of living tissue.

The 28 PNG files /workspace/B01.png through B28.png are simulated transmission measurements of different planar sections. There is no outline image. Each section may have its own rotation and isotropic scale. In the section plane x increases rightward and y downward. Each file is a 12-row, 832-column unsigned 16-bit array. Row j (zero based) measures parallel rays with detector axis at angle a = 15j degrees clockwise from x. Column i measures the line x cos(a) + y sin(a) = i - 415.5. For a total path length L through the solid, including all disjoint intervals, the recorded intensity is 65535 exp(-L/100) rounded to the nearest integer. The whole object is in the field of view.

For a line passing through the area centroid at clockwise angle theta from the positive column direction, I(theta) is the integral over the filled cross section of squared perpendicular distance to that line with respect to area. Use the in-plane direction minimizing I. Report the nearest multiple of 10 degrees modulo 180 in 0,10,...,170. For the second reading report the nearest integer to 4 log2(max I / min I), where the extrema are over all directions before angle rounding. The unquantized reference readings are more than two degrees and 0.2 index units from their respective rounding thresholds.

Save one JSON object with keys B01 through B28, each a list of two integers [weak-axis angle in degrees, anisotropy index]. All entries must agree exactly.

Sections adapted from Stephan Lautenschlager's Therizinosaurus model (Dryad, CC0).

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

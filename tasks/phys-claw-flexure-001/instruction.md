# Bending anisotropy in a restored dinosaur claw

Estimate the weakest geometric bending axis and anisotropy at 28 sections of the same published claw model. Assume a uniform solid occupying the entire bounded interior. These are geometric comparisons of a digital restoration, not measurements of the mechanical properties of living tissue.

Every image /workspace/B01.png through B28.png shows a single closed outer profile at a different section. Every profile has its own rotation and isotropic scale. The white trace is the boundary of the section. Fill it, including the region enclosed by the trace. Do not weight the perimeter alone. Pixel columns point right and rows point down. Each pixel is square. The antialiased boundary can be traced at intensity 120 on the 0 to 255 scale.

For a line passing through the area centroid at clockwise angle theta from the positive column direction, I(theta) is the integral over the filled cross section of squared perpendicular distance to that line with respect to area. Use the in-plane direction minimizing I. Report the nearest multiple of 10 degrees modulo 180 in 0,10,...,170. For the second reading report the nearest integer to 4 log2(max I / min I), where the extrema are over all directions before angle rounding. The unquantized reference readings are more than two degrees and 0.2 index units from their respective rounding thresholds.

Save one JSON object with keys B01 through B28, each a list of two integers [weak-axis angle in degrees, anisotropy index]. All entries must agree exactly.

Sections adapted from Stephan Lautenschlager's Therizinosaurus model (Dryad, CC0).

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

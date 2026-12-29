# Restore laterality and view records for fossil whale ear bones

A visualization archive mixed up paired renders of the two periotics of a fossil whale. Recover which side was used and the stage settings for every pair. The two sides are different preserved objects, not perfect mirrors. Use the successive silhouettes, broken edges, surface relief and the way nearby projections change together. Lighting is attached to the camera before any image rotation.

Only every second azimuth was preserved in the reference. The acquisition stage still moves in 30-degree steps. The two reference sheets /workspace/left.png (side 0) and /workspace/right.png (side 1) are each two columns by six rows of 384-square images without spacing. Within each of the two three-row blocks the azimuth progresses 0, 60, ..., 300 degrees in row-major order. The first block has tilt −25 degrees, the second +25 degrees. Angles describe this indexed stage, with no anatomical axis assumption.

The /workspace/archive.png sheet contains 18 records in three columns and six rows without gaps. Number them V01 to V18 in row-major order. Each record is 480 pixels wide and 240 high. Its left and right images are successive exposures of the same bone. The right exposure is one azimuth step (+30 or −30 modulo 360) from the left at the same tilt. Each record uses a common azimuth offset within ±7 degrees of the indexed settings and a common tilt offset within ±6 degrees. Each exposure was centre-cropped from 384 to 274 pixels square, resized to 240 square and stored with a shared clockwise quarter-turn rotation. No mirroring was applied. Stage settings and sides may recur.

Return a single JSON object with keys V01 through V18. Each value must be a list of five integers [side, nominal first azimuth, signed azimuth step, nominal tilt, clockwise rotation applied during storage]. Use azimuths 0 through 330 in increments of 30. Give rotation as 0, 90, 180 or 270. All labels must match exactly.

Derived from the fossil USNM 10300 models of Leslie, Peredo and Pyenson, CC BY 4.0. See NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

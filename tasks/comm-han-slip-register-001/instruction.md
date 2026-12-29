# Reassemble a photographic register of inscribed Han slips

A museum documentation project retains an overview of a bound group of slips and two other photographs taken from different positions. The working details were detached from their positions. Restore the cross-reference to the photographed display. This is a spatial inventory of surviving material. No ancient reading order or transcription is requested.

- /workspace/register.png is the reference view, upright as displayed. Use the central band between the two cords. 
- /workspace/details.png contains 42 vertical details from the two other photographs. Its grid has 8 columns. Each cell is 140 by 286 pixels with a centred 56 by 258 detail. Number the nonempty cells 1 through 42 from the top left in row-major order. Disregard the six empty cells at the end.
- Some details were turned by 180 degrees. There are no mirror reflections. Camera angle, magnification, exposure and individual slat tilt vary. Allow a small change of scale and local alignment. Compare sequences of ink strokes, material grain, splits and edges. A detail may include part of a neighbour. Use the centre of its matching region. All centres are at distinct horizontal positions. Some intervening slats have no detail.

Return exactly two arrays of integers in a single JSON object.

- "order" contains the 42 detail IDs from leftmost to rightmost centre in register.png.
- "turn" contains 42 angles in **detail ID order**, not spatial order. Give the rotation required to match the register, either 0 or 180 degrees.

Every entry of both arrays must be correct. Images adapted from photographs 06, 07 and 08 by Tbatb, CC BY-SA 4.0. See NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

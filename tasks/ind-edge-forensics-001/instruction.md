Recover the local diagnoses at 22 sites on carbide tools after machining titanium alloy. The scanning electron micrographs are from milling and reaming studies. For each /workspace/site_01.png through /workspace/site_22.png, classify the local feature at the centre of that site. The target is the published diagnosis at that site. Other damage can coexist in the same view.

Use these codes:
- A = adhered workpiece material, including a built-up edge or layer
- C = micro-chipping of the cutting edge
- F = the flank-wear land
- P = coating peeling or detachment

Each PNG is a 2 by 2 array of four 321 by 321 readings of the SAME site at native pixel spacing. The target in each quadrant is pixel (160,160) measured from that quadrant's top left, starting at zero. Blue (RGB 26,44,65) marks missing samples, including a small locator at the centre. Decode the palette PNGs as RGB (palette index 0 is blue). Every other pixel is a direct grayscale sample. There are no averages or inferred pixels. Shared masks hide printed annotations. Nothing can recover material underneath the original printing.

Use the top left quadrant as a reference. Each other quadrant differs from it by a multiple of 90 degrees about its centre and by the missing samples. To combine them, try the four quarter turns, match gray values at mutually visible pixels, then keep every directly observed value once. Inspect the structure around the centre in relation to the adjoining face and edge. Different sites may overlap, have different physical magnifications and be rotated or reflected relative to one another. No rotation, coordinate or intermediate image is requested.

Write /workspace/answer.json as a JSON object with the single key "fields". Its value must be an object with exactly the 22 keys "site_01" through "site_22" (no extension). For each site, give a single uppercase code as a string. Codes may recur. All sites must be correct.

Use a regular UTF-8 file (no symbolic links), at most 65,536 bytes. Use valid JSON without duplicate keys, NaN or infinities. An invalid or missing submission earns zero.

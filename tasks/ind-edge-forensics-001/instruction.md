Recover the local diagnoses at 22 sites on carbide tools after machining titanium alloy. The scanning electron micrographs are from milling and reaming studies. For each /workspace/site_01.png through /workspace/site_22.png, classify the local feature at the small central dot (pixel 160,160 in a 321 by 321 image, origin at upper left). The target is the published diagnosis at that site. Other damage can coexist in the same view.

Use these codes:
- A = adhered workpiece material, including a built-up edge or layer
- C = micro-chipping of the cutting edge
- F = the flank-wear land
- P = coating peeling or detachment

The views may overlap, have different physical magnifications and be rotated or reflected. Blue areas are withheld pixels, including the central locator. The other pixels show SEM intensity or a local average of visible SEM pixels around removed annotations. No material was imaged beneath the printed markings. The optional /workspace/radius.png is a common measurement map for all views. Its pixel value is 0 for a direct sample, 1 to 30 for the half-width in pixels of a square averaging window, or 255 for withheld data. Each average is computed exclusively from the radius-zero samples in that window, using the same locations across all views. Averages can blur edges and are provided only for context. The map is not another site.

Write /workspace/answer.json as a JSON object with the single key "fields". Its value must be an object with exactly the 22 keys "site_01" through "site_22" (no extension). For each site, give a single uppercase code as a string. Codes may recur. All sites must be correct.

Use a regular UTF-8 file (no symbolic links), at most 65,536 bytes. Use valid JSON without duplicate keys, NaN or infinities. An invalid or missing submission earns zero.

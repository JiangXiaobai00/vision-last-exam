Recover the local damage map for coated carbide tools used to machine titanium alloy. The ten SEM fields in /workspace/field_01.png through /workspace/field_10.png are views of worn cutting edges. Several features can coexist on one tool. Diagnose the feature indicated by each specified arrowhead, not the dominant condition of the whole field.

Use the original study's local annotation as the target, with these four reporting codes:
- A = adhered workpiece material, including a built-up edge or layer
- C = micro-chipping of the cutting edge
- F = the flank-wear land
- P = coating peeling or detachment

The orange-arrow fields show insert noses from one machining study. Red circles and red pointers there are analysis markers, not queries. The red-arrow fields are reamer details from a separate study, including magnified views. Ignore frame outlines and leader lines. Dark blue rectangles hide captions. The arrow tips themselves are retained.

The list below specifies the requested arrowheads as approximate (x,y) pixel positions measured from the top left, x rightwards and y downwards. Use the order written on each line. The order may differ from their spatial order.

field_01   red      (605,82)
field_02   orange   (240,680)  (462,453)
field_03   red      (328,262)
field_04   red      (721,207)
field_05   orange   (121,552)  (205,347)  (62,557)  (174,522)
field_06   orange   (259,664)  (400,478)  (486,425)
field_07   red      (374,130)
field_08   orange   (459,181)  (516,463)  (228,706)
field_09   orange   (106,755)  (386,416)  (370,580)
field_10   orange   (256,416)  (295,210)  (269,619)

Write /workspace/answer.json as a JSON object with exactly one key "fields". Its value must be an object with all ten field names above (no extensions) as keys. For each field, give a string of uppercase codes, one character per listed arrowhead in the specified order, with no spaces. Classes may recur. All positions must be correct.

Use a regular UTF-8 file (no symbolic links), at most 65,536 bytes. Use valid JSON without duplicate keys, NaN or infinities. An invalid or missing submission earns zero.

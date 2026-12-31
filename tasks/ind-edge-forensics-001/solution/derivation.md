# Reading the local diagnoses

First trace the cutting edge and the broad, rubbed flank land (F). At each tip distinguish material above the tool surface from a loss of material. A lip at the edge (BUE) and a thin sheet extending onto the face (BUL) both count as transferred material (A). For loss, distinguish an interruption of the cutting edge (C) from a boundary where the coating lifts off the face (P). Use the reamer enlargements to inspect these two patterns. Brightness alone does not identify the material.

For example, field_05 has four different diagnoses. The broad land is at the upper pointer. In the lower cluster the high pointer indicates edge loss, the middle one coating loss, and the far-left one transfer. Reading the requested order yields PFAC.

The table maps the paper labels to the requested order. Letters in the source column are [local panel IDs](../authoring/regions.json). A–F come from Figure 8 of the milling study and G–J from Figure 4 of the reaming study. See [NOTICE](../NOTICE). The supplied oracle emits these reference strings.

| Field | Source | Published features in query order | Codes |
|---|---|---|---|
| field_01 | J | Built up edge | A |
| field_02 | F | BUL → Flank wear | AF |
| field_03 | I | Micro chipping | C |
| field_04 | H | Peeling off | P |
| field_05 | E | Peeling of coating → Flank wear → BUL → Micro-chipping | PFAC |
| field_06 | D | BUE → BUL → Flank wear | AAF |
| field_07 | G | Adhered material | A |
| field_08 | C | BUL → Flank wear → BUE | AFA |
| field_09 | A | BUL → BUE → Flank wear | AAF |
| field_10 | B | BUE → Flank wear → BUL | AFA |

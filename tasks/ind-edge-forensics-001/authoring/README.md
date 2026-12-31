# Tool-edge evidence | local revision 4

## Reference and task

The published probes are retained, including all of the earlier model disagreements. See the [source ledger](derivation.md) and [attribution](../NOTICE). Fig. 8 from Özlü, Ulaş and Kara contributes 18 sites. The red EDS measurements and Table 9 support workpiece transfer at the study level. They are not individual chemical assays of every pointer. Zhang, Wang and Han describe Fig. 4(a), P1, P2 and (b) explicitly in the text. A includes adhered material, built-up edge and built-up layer. There are 12 A, 2 C, 6 F and 2 P. The oracle returns all 22 codes in a single JSON object. Repeated views are dependent observations.

## Solving from the task assets

At each central locator, align the three other quadrants to the first by testing quarter turns on overlapping non-blue samples, then take the union of matching readings. Trace the nearest continuous worn band along the flank (F), distinguish a local break of the cutting edge (C) from a coating step on the face (P), and look for a lip or thin layer of transferred material on the surface (A). Check the adjoining edge and face rather than classifying every bright region the same way. Each pointer has one published code and the verifier requires an exact match.

The quarter turn is unique in all 66 alignments with at least 25,810 matching pixels per correct alignment. Each alternative disagrees at 15,737 or more jointly observed pixels. The supplied [replay](align.py) reads only solver PNGs. The locator names a neighbourhood because some print covers the original centre. Registration uniqueness is a geometric result. The reference labels are the source authors' diagnoses. A unique material history, unaided human performance on the adapted images and superhuman difficulty have not been independently established. The original P2 enlargement is soft.

## How the views were made

The order is the same fixed random permutation as V2 and V3. A site uses a 321 by 321 native window, an orthogonal orientation and four complementary observations. No sampling under printed ink and no generated fill, interpolation, neighbourhood mean or enhancement are used. Every non-blue sample is the median of the three original channels at a single source pixel. The channel range threshold is 24, with two caption exclusion zones, a one-pixel safety margin and a radius-three locator. A palette index of zero shows withheld data in blue. All actual retained values are strictly positive. No material is recovered under the original printed marks.

The geometry addresses loss of surrounding evidence in V3. We kept the 24 original audit tracks on the twelve V3 errors, added two context tracks on each remaining site, and optimized visibility using four groups of shared exclusion patterns. The grouping uses class counts for balance. It does not select sites or diagnoses. In each of two sets of 11, each quadrant excludes the union of print locations across the set. Two relative rotation schedules allow a site to draw complementary samples. Blue outlines can still resemble arrows or circles from other samples. They are shared exclusions, not individual pointers. All masks in an unregistered file together identify just one of two sets with identical counts of all four labels. After real texture registration there are four distinct combined supports. Individual class proportions differ in the combined supports, so correlations after image alignment are possible. The best single constant per support gives 12/22 in either test, the same as always predicting A.

The original 24 track measurements are development checks used to improve visibility. They are not held-out evidence of expert accuracy. At half-width five, mean direct coverage in the target's own image went from 43.76% to 90.88%. All 24 improved. Even when allowing extra readings from matched neighbouring sites in both revisions, mean coverage went from 54.25% to 91.48%. Denominators exclude printed areas, caption regions and the margin. The three radii and all per-track counts are in [coverage.json](coverage.json) and [visibility.json](visibility.json). Full-frame direct coverage across all sites is 75.52%, including ink in the denominator. The disk of radius 25 retains 63.37% on average, minimum 54.31%, including the locator. A short remaining gap can still matter to a diagnosis. In a second check that does not depend on which contour was traced, every site improves over V3 at each of four centred disk radii (25, 50, 100 and 160 pixels). See [fixed-radii.json](fixed-radii.json). These are geometric coverage comparisons. They count each directly observed location once, with the entire in-bounds disk as the denominator.

## Reproduce

Use Python 3.11, Pillow 11.3.0, NumPy 2.3.2 and OpenCV 5.0.0 for the reference build. Place the two published PNG figures from sources.json in public/ using the given names. The decoded RGB hashes must match sources-reviewed.json. Run from this directory with new output folders.

```sh
python3 generate.py public rebuilt
diff -r ../environment/assets rebuilt/environment/assets
cmp ../tests/gt.json rebuilt/tests/gt.json
cmp manifest.json rebuilt/authoring/manifest.json
python3 independent.py public ..
python3 align.py ../environment/assets assembled > aligned-recheck.json
python3 controls.py
python3 overlap.py > overlap-recheck.json
cmp overlap.json overlap-recheck.json
python3 relative.py
python3 visibility.py public ..
python3 auditmore.py
```

The generator takes the frozen site order and source coordinates from v3.json and uses layout.json for the new geometry. The archived search can be replayed on x86 with Python and g++ using `python3 raw.py public`, `g++ -O3 -mpopcnt search.cpp -o search` and `./search 4 3`. Use the frozen layout for exact regeneration. Its entries are a support group and orientation for each site. The site order and GT are unchanged.

The independent program searches all 22 V1 registered source positions under eight orientations for each of 88 quadrants using a separate ledger and 4,096 sampled values. It checks every directly observed value and independently reconstructs each set's exact exclusion pattern before checking the packaged key and manifest. The repeated quadrants contain 5,253,347 checked observations including duplicates. All 88 matches were unique within this candidate space. The second-best mean absolute error was at least 8.46 gray levels. The source checks establish transfer from the papers, not independent metallurgist agreement.

## Shortcut and verifier checks

All PNGs have identical dimensions, sizes, palette and chunk layout. There are no red or orange pointers, sidecar coordinates, captions, query counts by field or left-to-right answer strings. The 28 constant and cyclic guesses scored zero. We tested all 66 possible changes to one otherwise correct code, 220 invalid values and 22 omissions. All failed. Texture matching across sites identified 16 connections in six multi-site groups. In each group's lowest-numbered coordinate frame, assigning F at the right, left, bottom or top extreme and A elsewhere gave 10, 12, 10 and 10 correct. These controls are limited to the stated rules. Public-image familiarity, coupled cues and more sophisticated visual strategies remain possible.

## Blind trial and version history

One GPT-6.3 Astra xhigh trial on the frozen V4 assets, with the prompt and 22 read-only PNGs in an isolated Docker workspace. The solver had Python and image tools, no container network, no web search, no previous session context and no grader or oracle files. The model returned a valid file with 11/22 correct and reward 0. The errors in reference-to-prediction order were 02 (A to F), 03 (F to C), 04 (F to C), 05 (C to P), 06 (A to F), 07 (A to F), 11 (F to C), 18 (F to C), 19 (P to F), 21 (F to C), 22 (A to F). See the [submission](astra-xhigh-1/answer.json), [grader report](astra-xhigh-1/report.json), [results](astra-xhigh-1/result.json), and [input hashes](astra-xhigh-1/input.json).

V1 used ten annotated fields, V2 added centered sites with individual measurement supports, V3 used one conservative shared support, and V4 supplies complementary native samples with no local means. The original three trials remain separate. Each version has one run, so differences do not establish pass rates. Prior errors informed visibility checks during development. No decisions on inclusion or ground truth used model accuracy.

| Site | Diagnosis | Key | V1 | V2 | V3 | V4 |
|---|---|---|---|---|---|---|
| site_01 | BUL | A | A | A | A | A |
| site_02 | BUL | A | C | C | C | F |
| site_03 | Flank wear | F | F | F | C | C |
| site_04 | Flank wear | F | F | F | A | C |
| site_05 | Micro chipping | C | C | P | F | P |
| site_06 | BUE | A | A | C | P | F |
| site_07 | BUL | A | P | C | P | F |
| site_08 | Peeling off | P | P | P | P | P |
| site_09 | BUL | A | A | A | P | A |
| site_10 | BUE | A | A | A | C | A |
| site_11 | Flank wear | F | F | F | F | C |
| site_12 | Adhered material | A | A | A | C | A |
| site_13 | Flank wear | F | F | F | F | F |
| site_14 | Built up edge | A | A | A | A | A |
| site_15 | BUE | A | A | A | A | A |
| site_16 | BUL | A | A | A | A | A |
| site_17 | Micro-chipping | C | C | F | F | C |
| site_18 | Flank wear | F | F | F | F | C |
| site_19 | Peeling of coating | P | P | C | P | F |
| site_20 | BUE | A | A | A | C | A |
| site_21 | Flank wear | F | F | F | F | C |
| site_22 | BUL | A | C | C | C | F |

## Error review

Five of six flank-wear sites (03, 04, 11, 18, 21) were classified as micro-chipping, while 02, 06, 07 and 22 were classified as flank wear instead of transferred material. Site 05 was classified as peeling rather than micro-chipping, and site 19 as flank wear rather than peeling. The solver reported using matching intensity samples and contextual overlaps. Even the best post hoc one-to-one permutation of the four predicted codes recovers only 15/22. The submitted answer remains unchanged. See [residuals](residual.json), generated with `python3 residual.py`.

The 11 failures include 7 remaining V3 errors and 4 new ones. V3 errors 09, 10, 12, 17 and 20 were corrected in V4. Five of the eleven failures (02, 04, 07, 18 and 22) have no remaining gap under the five-pixel check on either track. The other failures retain some gaps. These are measurements along chosen contours, so failure cannot be attributed solely to wear interpretation or solely to occlusion.

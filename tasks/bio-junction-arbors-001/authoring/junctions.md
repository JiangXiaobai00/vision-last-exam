# What distinguishes the crossings in this revision of #772?

The grayscale survey retains the same 81 JPEGs, the same 83 site columns and the same grading rule. The new measurements are two local pairs of detector projections at the resolution of that survey. They are taken from the instrument data, never drawn from a segmentation. The fields address the junctions identified during review. Their locations were deliberately selected for that purpose. The task asks for one partition.

## How to check the two alternatives

With Python, Pillow and NumPy, run the following from the task directory. These two checks read only the instructions and delivered images.

```sh
python authoring/measure_links.py .
python authoring/measure_gap.py .
```

The first program reassembles each detector in the common survey coordinates. Duplicate slab numbers in field B are spatially adjacent views. No data are interpolated. For each detector, lower an intensity cutoff from 255 and record when two sites first acquire a connected path. This is the largest minimum intensity along any connecting path. The script tests face neighbours (6) and all touching neighbours (26). It also expands each endpoint from one pixel to 3×3 in its own slab, reports all site contacts and repeats the face-neighbour check while removing one tile pair at a time.

| Question | Check on the supplied input | 6 / 26 neighbours |
|---|---|---|
| Does site 51 continue to both 66 and 74? | Field B, detector 1, from 51 | 130 / 130 to 66 and 114 / 114 to 74 |
| Can it belong to the neighbouring strand instead? | Field B, detector 3, from 2 | 109 / 113 to 45 but only 76 / 76 to 51 |
| Does the strand from 7 continue to 37 or 65? | Field A, detector 1 | 121 / 121 to 65 but only 77 / 86 to 37 |
| Is there signal on the other strand? | Field A, detector 2, at 37 and 65 | 249 at 37 and 16 at 65 |

**Central junction.** Site 51 is inside pair 6 of field B, at local row 34 and column 54. Detector 1 remains continuous through it on both sides. The detector 3 process from 2 to 45 stays distinct there. For instance, every integer cutoff from 87 through 109 preserves both intended connections at both junctions and excludes both disputed connections at the exact site columns. Even with the expanded endpoints the common interval 104 through 109 works. Assigning 51 to the second process would require jumping between distinct detector responses midway through the overlap. Following the first process out into the survey gives the cell with first site 10.

**Upper junction.** The bright detector 2 profile at 37 falls in pair 4 of field A. The adjacent detector 1 profile at 65 continues toward 7. A single summed image connects both profiles at lower cutoffs. Across the entire series the two profiles diverge. Continue to the corresponding survey branches, which place 65 with 3 and 37 with 27. The comparison is local. A given detector is active on several unrelated cells elsewhere.

**Why this much supplementary data?** The first 16 pairs span slabs 31–46 between 65 and 7. Removing any one breaks that connection. In field B, removing any of pairs 1–9 disconnects at least one tested continuation in the six-neighbour graph. Removing pair 10 reduces the 2–45 score from 109 to 79, just three above the competing 76. This check motivates the retained coverage within the chosen layout. It does not claim optimality among all possible encodings. Only ten site columns lie within the two fields.

**Gap by 70.** The missing row is in the expert mask. Survey slab 57, row 237, columns 600 and 601 has intensities 87 and 91, compared to a stack-wide 99th percentile of 28. Leave out that row and fit the ridge centre on the five rows on either side independently. Predictions are columns 600.705 and 600.643. At minimum intensities 29, 55, 70, 80 and 90, site 70 connects across the row to (57,238,601) within the survey. No supplemental detector data were used at this location.

## Ground truth and limits

[FISBe](https://zenodo.org/records/10875063) supplies the full-volume expert annotations, distinct from the detector values. Directly querying the raw 12-channel instance array at the 83 columns recovers the same partition as the archive-based check in the README. Each 5×5 neighbourhood across the corresponding ten original sections contains only one instance. Independent decoding of the raw detector array reproduces the 375,808 displayed values exactly.

The supplementary fields resolve specific disputed contacts. Elsewhere an observer still has to integrate direction, local contrast and changes in focus. Weak stretches occur in the arbors beginning at sites 1, 4 and 29. A single hard threshold cannot trace every branch. Run `python authoring/support.py . gt.npz` with the same masks as in the README to check the mean signal against eight displaced copies of the projected supports. The respective means are 6.20, 4.58 and 7.70 versus maximum displaced means of 1.58, 2.44 and 2.35. This is a label-guided visibility check. It does not establish a unique solution on its own.

## Prior versions

In the prior grayscale-only task, GPT-6.3 Astra xhigh scored 0/1 (80 of 83 entries). It interchanged 37 and 65 and assigned 51 to 2. A wider detector pilot with the same sites and 37 sheets at single-section resolution passed 1/1. Those 37 sheets are absent here. Two earlier exploratory colour pilots with different depth sampling also passed once each. None of those results is counted as a trial on the present input.

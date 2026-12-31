# Local revision 2 — printed marks and position controls

## What stayed fixed

All 22 source positions, original diagnoses, four-code mapping and the all-correct rule are retained. See [NOTICE](../NOTICE). The two original papers are [Özlü et al., Fig. 8 + Table 9](https://doi.org/10.3390/lubricants13080363) and [Zhang et al., Fig. 4](https://doi.org/10.3390/ma15145027). The first plate contributes 18 pointers, the second four. The authors identify the local features. EDS spots support transfer generally and are not per-tip chemical assays. The reamer panels include enlargements. The 22 views are not independent specimens.

The first version exposed annotated arrows, a few EDS circles, the number of queries on each field, and relative left/right ordering. After seeing the key it was possible to exploit these regularities. A perfect diagnostic included a one-off lookup. It was not a blind solve.

## What changed

Every site now uses the same 321 × 321 output, centred on the original probe. Orthogonal rotations/reflections are pixel permutations. During development we explored balancing orientations and overlap of annotation regions. The index lists in layout.json preserve that provenance. Their grouping is not used to compute separate maps, and membership is not supplied. The order of sites is a fixed shuffle. There is no per-field grouping or query list. All site PNGs have the same byte count, blue mask, and measurement radius at every coordinate.

The shared window half-width is the smallest of 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18 that has at least 20% usable samples in every view, considering only the in-bounds area. We exclude chromatic ink (maximum minus minimum channel > 24), two caption bands and a one-pixel margin. Each source sample is the median of its three channels. Box means exclude the invalid samples specific to each site, with nearest-integer rounding. Radius 0 is a direct reading. Blue denotes no reading, including a radius-six disc at the target. The two floating blue regions and edge cutouts are identical across all sites. The central dot specifies the feature's neighbourhood even where the original pointer obscured the exact pixel.

These are derived measurements. Means do not recover hidden morphology. Per-site usable samples inside a window can differ. Matching overlaps by real texture, incidental effects of aggregation, and recognition of public images remain possible. The changed crop and averaging can affect difficulty. There is no claim of a unique underlying material history, an unaided professional blind solve or demonstrated superhuman difficulty.

## Reproduction and independent tests

Use Python 3.11, NumPy, OpenCV and Pillow. The reference build used NumPy 2.3.2, OpenCV 5.0.0, Pillow 11.3.0. Download the two source figures listed in sources.json into an empty public/ folder under this directory. Use the filenames in that file. Publisher PNG encodings vary. The generator checks decoded RGB dimensions and hashes from the archived originals before processing.

From this directory, with rebuilt/ absent:

```sh
python3 generate.py public rebuilt
python3 independent.py public ..
python3 controls.py
```

The first command generates inputs, audit mapping and GT. Compare with the shipped assets, manifest and tests/gt.json. The second independently verifies the shipped inputs, writing independent.json. It searches all 22 V1 registered source locations under eight orientations using 4,096 directly observed pixels. It reads neither the V2 layout nor the assignment for the search. It checks uniqueness within these candidates, then separately reconstructs every output value and the common radius map with integral images. Only after matching does it compare codes to the key. check.json is the earlier independently read location ledger. Columns are original field, crop x,y, plate x,y, reference code, distance to reference and runner-up in plate pixels. This checks provenance and transcription, not independent metallurgical consensus.

The third command tests annotation-only and metadata-only equivalence and exercises the public grader with 66 single substitutions, 220 invalid fields and 22 missing fields. The 28 fixed guesses are four constants and 24 cyclic patterns. These are diagnostics, not model trials. All score zero. There is no exposed cross-site difference in the red/orange channel test, centre, colour mask or the radius map. Pixel detail is deliberately allowed to vary.

## Overlap stress test

Run `python3 overlap.py > overlap.json` and then `python3 relative.py` in this directory. The matcher uses only the 22 site PNGs and radius.png. It searches exact 5×5 patches wholly composed of direct samples, with distinctive corners. It requires ten matching patches voting for one orthogonal transform and integer offset. We found 15 pairwise matches in six connected groups, all confirmed against the source after prediction. Some related views remain separate under this conservative threshold.

To test a residual position prior, use the lowest-numbered site as the coordinate frame of each component. Assign F to one spatial extreme in each non-singleton component, A otherwise. Taking the right, left, bottom or top extreme gives 10, 12, 10 and 12 correct respectively. These controls require actual texture registration. Results are specific to this frame convention. They do not rule out aligning to a physically inferred edge or solving by another visual method.

## Disposition

Preserved as an intermediate experiment. A common window size does not ensure a common set of contributing pixels. On identical linear ramps, 38,155 displayed positions have different sampling centroids between sites. This analytic control diagnoses a possible residual annotation channel. It does not establish what the model used. V3 is the separate successor using the intersection of all valid sample locations.

## Blind run

One independent GPT-6.3 Astra xhigh Codex CLI trial, with Python and image inspection tools in an offline Docker workspace, web search disabled. The only task materials supplied were the prompt and the 23 PNGs. Valid submission. 15/22 correct, reward 0. No rerun or selection. See [result](astra-xhigh-1/result.json), [answer](astra-xhigh-1/answer.json), [report](astra-xhigh-1/report.json) and [comparison to the original sites](astra-xhigh-1/comparison.json). The comparison was created after grading. The original version's run remains separate.

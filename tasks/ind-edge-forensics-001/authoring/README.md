# Source and review notes

The target is the feature named at each original arrow tip. There is no new claim about the complete failure history, exclusive mechanism of a whole tool, or a chemical identification from intensity alone. The cited authors made the assignments. Independent verification here checks transcription, image registration and the scorer. It does not amount to multiple metallurgists agreeing.

## Source plates and codebook

* [Özlü, Ulaş and Kara, Lubricants 13 (2025), 363, Figure 8](https://doi.org/10.3390/lubricants13080363). A/B, C/D and E/F in regions.json are the original left/right panels, top to bottom. Use the orange morphology arrows only. The red EDS spot arrows are a separate annotation layer. All 18 orange arrows were retained. The four pointers on E refer to four different local features at one nose. Reading them from highest to lowest in the original plate gives flank wear, micro-chipping, peeling of coating and built-up layer. Use the shuffled order in the task.
* [Zhang, Wang and Han, Materials 15 (2022), 5027, Figure 4](https://doi.org/10.3390/ma15145027). G is the adhered material in (a), H and I are the P1 and P2 enlargements of (a), J is the built-up edge on (b). The unrelated stair-step pointer and magnification boxes do not define diagnoses. The authors distinguish peeling on the rake face from edge micro-chipping. These panels do not depict an additional four independent tools.
* A groups all transferred material including a built-up layer and a built-up edge. F designates the flank wear land. C is edge micro-chipping, P is peeling of the coating. Both papers are CC BY 4.0. Refer to NOTICE.
* In the first article, Table 9 lists 63.31, 64.06, 65.26 and 63.05 wt% Ti and 3.70, 4.20, 2.16 and 2.99 wt% V at spectra 1–4. The authors interpret these spots as support for workpiece transfer. The red spot centers are **not** identical to the orange probe positions. The spectra cannot verify all 22 annotations, particularly chipping versus coating loss on panel E.
* A visible boundary of the coating and a small local loss of cutting-edge material can look alike in 2D. Inspect whether the discontinuity follows the skin of a face or interrupts the cutting edge. A broad rubbing land and raised/smeared transfer have different morphology. These cues are not a proof that every diagnosis could be independently reproduced on an unlabeled specimen.

## Reproduction

Use Python 3.11, Pillow 11.3.0, NumPy and OpenCV (checked with 5.0). Download the two images in sources.json into a folder called public using their recorded basenames. Check each SHA-256. From this directory run:

```sh
python3 generate.py public ready
python3 verify.py public ready
```

The generator writes native-resolution crops and masks caption bands with an opaque fill. There is no generative fill or reconstruction. It uses a fixed shuffle for the view and probe order. The reader uses separate reference points transcribed from scaled plates. It recovers crop origins from intact pixels by normalized correlation, checks every unmasked pixel, checks an intact 31-by-31 area and arrow color at each probe, then matches source points one-to-one. check.json lists field, query x/y, original x/y, independently read code, distance to nearest reference and runner-up in source pixels. Agreement cannot establish uniqueness of the physical mechanism.

The solution script emits the gold map. It is a scoring control only. The blinded model has no access to the scripts or reference map.

## Blind result and review image

One GPT-6.3 Astra xhigh trial using Codex CLI, Python and image inspection in a Docker workspace with network disabled and web search off. Only the ten PNGs and the [original prompt](astra-xhigh/instruction.md) were supplied. No answer key, source plates or authoring files were mounted. The submission adds one file-format paragraph to describe existing validation rules. All image bytes, classifications and grading code are unchanged.

[Run record and hashes](astra-xhigh/run.json) · [Answer](astra-xhigh/answer.json) · [Verifier report](astra-xhigh/report.json) · [Reference table](../solution/derivation.md)

The answer was valid. Reward 0, with 7/10 complete fields and 19/22 tips correct. A 9/12, C 2/2, F 6/6, P 2/2. The model recovered 3/6 built-up layers (BUL) and 6/6 other transfers. All three errors concern a thin layer of added material. The paper's orange BUL labels are visible below. Red EDS spots are separate measurements.

| Crop | Field and 1-based tip | Task pixel | Published label | Model |
|---|---|---|---|---|
| Top | field_06 #2 | (400,478) | BUL → A | P, coating loss |
| Middle | field_09 #1 | (106,755) | BUL → A | C, micro-chipping |
| Bottom | field_10 #3 | (269,619) | BUL → A | C, micro-chipping |

![Three crops of the labelled milling plate, in table order](bul-comparison.jpg)

Figure 8 crops from Özlü, Ulaş and Kara, CC BY 4.0. See [NOTICE](../NOTICE). Run `python3 comparison.py` from this directory with the source file in public/ to rebuild this review image.

## Replay without another model call

From the task directory, with Python, NumPy, Pillow and OpenCV available:

```sh
set -eu
tmp=$(mktemp -d)
cp authoring/astra-xhigh/answer.json "$tmp/"
VLE_LOG_DIR="$tmp" VLE_WORKSPACE_DIR="$tmp" bash tests/test.sh
cmp "$tmp/report.json" authoring/astra-xhigh/report.json
python3 authoring/checks.py
(cd "$tmp" && python3 "$OLDPWD/authoring/baseline.py")
cmp "$tmp/controls.json" authoring/controls.json
```

The scorer rejects all 66 one-letter substitutions, 70 malformed field values and 10 missing fields. As a limited diagnostic, nearest neighbours from other fields using position, size/count or both (k = 1, 3, 5) yield 8–12/22, compared with 12/22 for always returning A. These checks do not measure human accuracy or rule out every shortcut.

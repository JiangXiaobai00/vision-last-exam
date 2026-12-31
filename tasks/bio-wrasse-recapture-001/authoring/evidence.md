## Link audit

The first and final years of the surveys have 70 and 31 eligible individuals respectively after requiring paired sides, a transponder, the same confirmed reproductive phenotype, no suspected tag loss and no blur flag. One tag crosses the six-year gap. Include it and fifteen randomly drawn other individuals on each side, then randomize order. No overlap other than that one is present.

Use `python checkfish.py MELOPS_DIRECTORY TASK_DIRECTORY` with the original metadata and Melops_head.zip. The script matches rendered half-panel pixels to source records, bypassing the shuffle. It joins the left series and the right series separately, then verifies dates, tags, length, sides and sighting number. Both joins give the same sole pair. They are two checks against one field record.

| Panel | Date | Transponder ID | Length (mm) | Sighting |
| --- | --- | --- | ---: | ---: |
| a11 | 2018-07-06 | 422233 | 106 | 1 |
| b04 | 2024-08-28 | 422233 | 149 | 2 |
| a03 | 2018-09-06 | 422434 | 122 | 2 |
| b06 | 2024-08-28 | 464188 | 123 | 2 |

For the right flank of a11 and b04, compare the break between the cheek and operculum and the isolated pale blue spot behind it, above the transverse lines. The stripe beneath the eye and the next lower stripe bend differently near the gill cover. The left flank provides a second check on the shape and spacing of the lower bands. In a03 and b06 the general diagonal striping is similar, but the pale traces on the left operculum differ in their bends and branching. Glare affects the upper part of a11 in particular. These are inspection cues, not an independent reading of the tag number.

## Negative controls and human evidence

`python fish_cv.py TASK_DIRECTORY` uses grayscale, locally equalized and opponent-colour versions with SIFT and ORB. Count geometrically consistent correspondences on both sides, varying the descriptor ratio from 0.65 to 0.95. In none of 24 settings was the true pair first, even allowing ties. This tests generic keypoint matching, not all possible visual methods.

The [dataset paper](https://www.nature.com/articles/s41597-026-07045-1) reports excellent human performance (mean 132.25/135) on a different two-choice exercise with intervals up to 2,045 days. Here both encounters must be found among 256 possible pairs, all with the same phenotype, and the match is 2,245 days apart. There is no measured human rate on this exact panel. The identity is verified by the tag. Visual identity from pigmentation is an inference.

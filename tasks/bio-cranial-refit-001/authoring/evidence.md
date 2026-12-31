## The essential exchange

The answer from the blind trial is a feasible matching. Every selected contact is real. It is also the result of taking the largest available contact and removing its two endpoints at each step. This equality describes the submitted pairs and does not presume how the solver derived them.

| Contact | Released area | Area recomputed on the archived interface | Used by |
| --- | ---: | ---: | --- |
| 1–7 | 0.01804330 | 0.01804342 | Both |
| 3–11 | 0.00253269 | 0.00266007 | Both |
| 5–8 | 0.03183560 | 0.03879424 | Trial |
| 4–9 | 0.00751902 | 0.00801084 | Trial |
| 2–5 | 0.02492158 | 0.02492158 | Optimum |
| 8–9 | 0.01624542 | 0.01624542 | Optimum |
| 4–10 | 0.00747413 | 0.00895661 | Optimum |

All areas are squared model units. In the released contact graph the three replacing joins yield 0.04864113 versus 0.03935462 for the two removed joins. This exchange is the bottleneck for a first round. The largest local contact, 5–8, blocks both 2–5 and 8–9.

## Verification

Set HYLO to the unpacked test/000103638/v00 directory as for build.py. Run `python auditrefit.py TASK_ROOT` with NumPy and Pillow. The builder branches on unused pieces. The independent audit instead visits each contact and extends partial matchings that have both ends free. Among 638 feasible plans on the 23 annotated contacts (including the empty plan), the top two scores are 0.06921712 and 0.06668443. The maximum is unique. There are 140,152 ways to pair subsets of twelve distinguishable pieces before testing geometry, including the empty set.

The audit also reads the original compressed contact-face indices and computes areas by Heron's formula from the fragment mesh. These sums differ from the contact graph for some pairs, most prominently 5–8. The cause is not assumed. Using just these face sums also returns the same unique optimum (0.07082711 versus 0.06845435 for second). Dropping triangles smaller in area than a projected pixel, or retaining only faces whose centroids agree with a scanned parent surface to within one lateral pixel in depth, each preserves the winning set. By area, the fraction passing this last check ranges from 95.64% to 100% for the five selected interfaces.

The visibility check uses the source labels to locate the interfaces. It checks sampling and does not constitute an independent image-only solver. The objective uses the published contact surfaces rather than a presumed zero separation in the simulation's first frame.

An earlier local pilot on this same scene asked only for the largest loose-piece pair and omitted the main remnant. Xhigh correctly returned 1–7 there (1/1). The pilot was never posted. The current version includes the main remnant, uses a different numbering, a larger field of view and a single optimization over all pieces. Its result is reported separately.

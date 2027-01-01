Recover the partition of the numbered sites by neuron in a confocal survey. Each site is on a single labelled neuron. Processes may overlap in projection.

In /workspace, z00.jpg through z80.jpg show the maximum of summed fluorescence within each slab of five optical sections. The final slab has just one section.

Two local detector sheets are registered to this survey. Each tile is a pair of grayscale images of the same rectangle, side by side. Each half shows one detector's maximum over the same slab, with the same display curve for all detectors. A detector can respond to multiple neurons. Tile order is row-major with no gaps. Coordinates below refer to the top-left pixel of either half in survey coordinates.

- field_a.png has four rows of four tiles. Each half is 96 rows by 64 columns, starting at (256,656). The tiles cover slabs 31 through 46 in order, with detectors 1 and 2 from left to right.
- field_b.png has five rows of two tiles. Each half is 80 rows by 112 columns, with detectors 1 and 3 from left to right. The first four tiles start at (336,464) and cover slabs 51 through 54. The next three start at (416,392) and cover slabs 54 through 56. The final three start at (496,320) and cover slabs 55 through 57.

The following triples are zero-based (slab, row from top, column from left), in site order starting with ID 1.

(46, 632, 697), (56, 556, 365), (62, 316, 615), (70, 555, 589), (42, 354, 287), (44, 503, 658), (46, 340, 662), (53, 816, 122), (31, 642, 141), (58, 211, 615), (35, 589, 205), (31, 608, 149), (68, 780, 104), (34, 607, 161), (39, 525, 259), (61, 679, 695), (70, 615, 633), (26, 477, 396), (70, 222, 531), (37, 610, 691), (58, 689, 664), (46, 751, 448), (51, 607, 651), (31, 409, 658), (54, 616, 569), (33, 482, 639), (60, 74, 875), (35, 357, 326), (60, 743, 663), (29, 292, 391), (70, 572, 605), (28, 341, 627), (29, 408, 319), (54, 764, 231), (54, 75, 624), (70, 106, 678), (34, 282, 680), (41, 912, 328), (45, 725, 631), (37, 293, 326), (56, 741, 247), (38, 449, 669), (73, 600, 377), (51, 656, 694), (51, 363, 541), (68, 404, 592), (70, 627, 664), (42, 898, 13), (41, 617, 691), (31, 377, 653), (55, 450, 446), (63, 271, 341), (43, 735, 603), (53, 664, 297), (44, 237, 363), (53, 699, 271), (70, 181, 464), (27, 606, 190), (21, 529, 477), (36, 558, 233), (41, 627, 506), (25, 375, 580), (57, 676, 697), (37, 743, 589), (31, 271, 704), (51, 338, 560), (46, 249, 758), (48, 873, 175), (54, 732, 649), (59, 163, 597), (62, 144, 639), (47, 200, 693), (69, 544, 564), (55, 569, 363), (55, 425, 484), (33, 765, 347), (67, 648, 705), (56, 561, 372), (48, 727, 643), (54, 294, 604), (66, 202, 394), (47, 523, 661), (48, 378, 893)

Write /workspace/answer.json as a UTF-8 JSON object of at most 65536 bytes with just the key "owners" and 83 JSON integers in site order. For each site return the smallest site ID belonging to the same cell, including itself. All entries must agree.

Derived from Mais et al., FISBe, and Janelia FlyLight, CC BY 4.0.

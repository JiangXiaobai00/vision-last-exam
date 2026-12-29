# Reconstruct a strong-lens catalogue with incomplete coverage

A galaxy cluster lenses background sources. Recover all 22 complete triples in a list of 96 measured detections. Each triple represents three images of the same physical feature. Distinct features of a single galaxy count separately. The other 30 detections have no counterpart in the list. Use only the listed detections. No branch assignments, redshifts or lens model are supplied.

The two lossless colour plates in /workspace come from the same observation. They share a pixel grid, without rotation, reflection or rescaling between files. Coordinates below are zero-based pixel centres, x to the right and y down. north.png starts at global (0,0). south.png starts at (0,810). Both are 2210 by 1030 pixels, so their 220-row overlap is the same sky. Each measured position is a pointer to the target, not a segmentation of it.

    id x y
    S01 438 1067
    S02 335 827
    S03 171 603
    S04 1300 409
    S05 582 346
    S06 1403 1395
    S07 1302 415
    S08 1513 1590
    S09 542 513
    S10 1720 1149
    S11 1576 1453
    S12 634 1306
    S13 950 492
    S14 717 139
    S15 500 887
    S16 597 322
    S17 1530 388
    S18 513 562
    S19 568 361
    S20 753 210
    S21 1627 705
    S22 1835 907
    S23 380 502
    S24 657 439
    S25 741 601
    S26 1011 292
    S27 1772 1116
    S28 1896 716
    S29 1746 735
    S30 1757 1560
    S31 1066 1332
    S32 489 292
    S33 954 753
    S34 1605 1133
    S35 996 245
    S36 1627 666
    S37 1905 1405
    S38 1622 511
    S39 1171 492
    S40 840 530
    S41 1950 773
    S42 1634 693
    S43 1783 662
    S44 2101 1102
    S45 1710 1229
    S46 585 341
    S47 1549 749
    S48 1621 636
    S49 1611 640
    S50 545 397
    S51 958 480
    S52 250 388
    S53 626 407
    S54 1643 1135
    S55 1771 673
    S56 1340 1627
    S57 989 374
    S58 504 1053
    S59 1292 426
    S60 980 544
    S61 1328 1506
    S62 1244 528
    S63 402 920
    S64 2042 1079
    S65 691 387
    S66 1242 924
    S67 347 755
    S68 1078 427
    S69 1804 880
    S70 429 702
    S71 919 816
    S72 1673 1317
    S73 1619 511
    S74 1782 1262
    S75 1103 447
    S76 1756 1069
    S77 1948 663
    S78 671 1050
    S79 307 929
    S80 1425 1573
    S81 824 151
    S82 1836 744
    S83 233 425
    S84 1376 1576
    S85 439 1014
    S86 1005 565
    S87 651 1015
    S88 514 728
    S89 1474 1528
    S90 1626 509
    S91 510 244
    S92 746 193
    S93 799 596
    S94 560 376
    S95 1631 699
    S96 1245 524

Return an object with one key "families". Its value must be an array of 22 arrays of three string IDs from S01 through S96. Use 66 distinct IDs and omit the remaining 30. The order within and between triples does not matter. The partition and exclusions must be exact.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

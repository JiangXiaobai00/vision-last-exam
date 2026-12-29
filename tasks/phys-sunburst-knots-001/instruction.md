# Cross-identify star-forming regions behind a cluster lens

Six partial views A through F of one strongly lensed galaxy have been identified in a cluster field. A catalogue lists compact emission features in each view. Reconstruct which detections are repeated images of the same physical region. Only match entries in the list. Other visible light may belong to an unlisted feature, a foreground galaxy or a star.

The files A.png through F.png in /workspace are unmarked RGB cutouts from a common Hubble mosaic, all at the same scale and orientation. Positions below are catalogue estimates on these cutouts. The centre of the top left pixel is (0,0), x increases rightward and y downward. Expect registration uncertainty of order one to two pixels and partially blended peaks. Use the listed location to identify a feature, not necessarily the brightest pixel near it. Neighbouring cutouts can overlap. Use each entry only in its own view.

Additional observations color_1.png through color_4.png in /workspace are unmarked three-filter strips (F140W, F606W, F410M as red, green, blue). They emphasize differences between optical light, UV continuum and Lyman-alpha emission. They are independently rotated and scaled. In strip 1, A and B flank the central fold, with A to the left. In strip 2, C is on the left and D to its right. Strips 3 and 4 contain E and F, respectively. Filter stretches differ between the two products. The known bright compact emitter is detected at 105, 208, 307, 408, 502, 608, in panel order. These six detections are one family.

Lensing preserves local surface brightness before instrumental blurring but changes flux, apparent size, shear and parity. Use local neighbourhoods, colours, relative geometry and consistent matches across all views. Opposite sides of a fold can be reflected. A single linear map or a single ordering along the entire arc need not work.

The following completeness information is known for the supplied list. A family has at most one detection per view. Exactly six families occur in all six views. One further family occurs in A and B only, one in A, B and D only, one in A through D only, three in C and D only, and two in E and F only. These are catalogue memberships, not claims that a feature is physically absent in any other view.

    view  id       x       y
    A    101   107.3   110.4
    A    102   115.7   120.2
    A    103   113.8   116.2
    A    104    88.6   107.2
    A    105    83.7   105.5
    A    106   112.5   106.5
    A    107   107.9   113.6
    A    108   124.4   117.0
    A    109   118.8   115.6
    B    201   105.5   111.9
    B    202   135.5   118.4
    B    203   114.5   112.3
    B    204   101.1   114.6
    B    205   100.0   108.5
    B    206   115.5   101.7
    B    207    92.5   107.7
    B    208   140.6   119.8
    B    209   116.6   109.7
    C    301   125.8   127.8
    C    302    94.4    98.4
    C    303   136.8   137.4
    C    304   102.4   100.9
    C    305    86.9    99.1
    C    306   111.0   112.4
    C    307    83.2    87.2
    C    308   128.4   113.0
    C    309   107.9   108.2
    C    310   131.2   132.9
    D    401    59.4    49.6
    D    402   101.6    91.8
    D    403   107.5   100.8
    D    404    88.4    84.2
    D    405    52.8    60.3
    D    406   159.8   156.2
    D    407    84.0    81.2
    D    408   179.2   167.7
    D    409    49.1    58.1
    D    410   117.8   109.4
    D    411    43.9    54.0
    E    501   117.8   112.5
    E    502   114.0    37.8
    E    503   112.2    43.4
    E    504   111.9    50.1
    E    505   115.0    60.8
    E    506   107.4   195.0
    E    507   108.2    26.9
    E    508   106.5   189.4
    F    601   147.9   162.3
    F    602   141.3   155.6
    F    603   144.0   154.2
    F    604   132.5   135.4
    F    605    68.1    52.2
    F    606   151.3   171.5
    F    607    75.2    59.7
    F    608   158.2   171.6

For every detection in B through F report the smallest detection ID in its family, including its own ID when it is the first member. A entries already have their own IDs as family labels. Return one JSON object with exactly the keys "B", "C", "D", "E", "F". Each value is an array of integer family labels, in increasing order of the detection IDs within that view, with lengths 9, 10, 11, 8 and 8 respectively. IDs must match exactly. There is no numeric tolerance on identifiers.

Image credits for A–F: ESA/Hubble, NASA, Rivera-Thorsen et al. Cropped from the original. Colour strips from K. Sharon et al., The Astrophysical Journal 941, 203 (2022), cropped from the colour panels of Figure 2. Full credits and changes are recorded in the accompanying NOTICE.

Save only the requested JSON in /workspace/answer.json (UTF-8, at most 65536 bytes). Use exactly the specified fields and lengths, distinct object keys and finite numbers. Where integers are required use JSON integer literals. Booleans are never numbers. Object key order and whitespace do not matter. All requirements must pass together. Reward is 1 for a complete valid result and 0 otherwise.

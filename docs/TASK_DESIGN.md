> **Language / 语言:** **English** | [中文](TASK_DESIGN_zh.md)

# VLE Task Design & Acceptance Criteria

This document specifies the content and quality standards for new tasks (`[Task]`) and benchmark audits in **Vision's Last Exam (VLE)**. Once automated CI checks pass, reviewers evaluate submissions against these **4 criteria**. For repository layout, submission commands, and attribution rules, see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 1. Task Positioning & Originality

### 1.1 Domain Classification

- **Principle:** Classify by the core scientific or application discipline of the target phenomenon, not by the recording device or generic tool (e.g., phone video of tapping watermelons for ripeness belongs in `bio-*`, not `art-*`; matching indoor multi-view photos to a floor plan belongs in `geo-*`).
- **New domains:** Tasks fitting one of the existing 12 domains must use the corresponding prefix. To introduce a domain outside the existing 12 (e.g., astronomy, materials chemistry, robotic manipulation, ocean/meteorology), open an `[Idea]` Issue to confirm a new prefix before building the PR.

### 1.2 Capability Classification

Classify by the **primary bottleneck that defeats human observers**:

- **I. Micro-Perception:** An individual signal lies beyond human sensory thresholds (sub-threshold scale, low contrast, brief transient, microscopic/clinical lesion, or millisecond-scale audiovisual offset).
  - **Examples:** `comm-paper-impressions-001` (inkless paper impressions), `med-ultrasound-lesion-001` (lesion tracking in ultrasound sweeps), `art-av-tapdance-sync-001` / `bio-av-horse-gait-sync-001` / `ind-av-lathe-sync-001` (pure audiovisual rhythm alignment).
  - **Common misclassifications:** Engine-fault diagnosis (`ind-machine-fault-av-001`), welding voltage inference (`ind-mig-welding-001`), rolling-shutter guitar pitch decoding (`music-guitar-rollingshutter-001`), and geolocation (`geo-geolocation-001`) invert hidden physical states or locations and belong in **III. Super-Decoding**.
- **II. Hyper-Capacity:** Each individual step or element is tractable for a human, but target count, sequence length, multi-layer spatial folding, or dense occlusion exceeds human working memory capacity.
  - **Examples:** `game-jigsaw-reconstruct-001`, `art-origami-crease-001`, `art-papercut-*`, `game-mahjong-shuffle-001` (136-tile shuffle tracking).
  - **Common misclassifications:** Speed, heading, and ball-trajectory dynamics (`trans-f1/rally/rail-speed`, `sport-cueball/snooker/tennis`) are physical inversions rather than high-capacity state tracking and belong in **III. Super-Decoding**.
- **III. Super-Decoding:** Inverting hidden physical quantities, internal states, occluded actions, semantic content, or geographic location from visible or audiovisual surface observations.
  - **Examples:** Hidden-object counting or liquid fill-fraction inversion (`phys-balloon-count-*`, `phys-hidden-prop-av-001`), shake-table resonance (`geo-shaketable-drift-001`), rotary pulley phase (`ind-pulley-phase-001`), odometry/speed, lip reading, silent instrument transcription, and geolocation.

### 1.3 Originality & Duplication Policy

- **Core criterion:** Whether the underlying visual bottleneck or physical inference mechanism undergoes a qualitative change.
- **Not accepted (near-duplicate reskins):** Changing only the video source, scene, subject, language, or item count while retaining the same underlying solving mechanism (`v0.1` multi-variant series are retained as frozen baseline items; pure near-duplicate reskins are not accepted). When a same-source or same-series derivation introduces a clear new dimension or difficulty leap and is accepted by exception after review, it is credited at `0.25` points (capped at `1.5` points per source, see [CONTRIBUTING.md](CONTRIBUTING.md)).
- **Strict review (adjacent tasks):** Same domain with a distinct physical/visual mechanism (e.g., silent piano key geometry vs. fretless erhu bowing vs. rolling-shutter string standing waves), or a qualitative leap in information deprivation and complexity (e.g., 52-card shuffle to 136-tile identical-back mahjong shuffle). Crowded categories (especially Capability III) are held to a stricter bar.
- **Prioritized:** New domains outside the current 12, or wholly original paradigms within existing domains—particularly strengthening **II. Hyper-Capacity** and **I. Micro-Perception**.

---

## 2. Difficulty Threshold: Beyond Human Limits & Frontier Self-Evaluation

### 2.1 Beyond Human Visual & Reasoning Limits

VLE requires **both** anchors (**AND**, not frontier failure alone): **(1) Superhuman visual/physical capability** (positioning floor) **and (2) genuine frontier-model difficulty** (screening bar). Even when trained observers are allowed unlimited pausing, frame-stepping, slow-motion playback, and zooming, the task must remain practically unsolvable reliably within reasonable time. Specialized scientific, clinical, and engineering domain knowledge is welcome, provided the core bottleneck remains superhuman visual perception/inversion and ground truth comes from an independent objective channel (not human hand-tracings). Five task classes are **not accepted**:

1. **Explicit state collapse:** Difficulty stems solely from playback speed; frame-stepping exposes every intermediate state directly (e.g., an unoccluded Rubik's cube or 15-puzzle—requiring full body occlusion with hands-only kinematics to remain valid).
2. **Routine static perception & saturated multi-image classification/segmentation wrappers:** Tasks already solved reliably by static vision models (standard camouflaged object detection, single-ripple source localization, static cable endpoints, routine person Re-ID, or high-contrast hand-traced static segmentation), as well as **standard static-image classification, detection, or segmentation wrappers** that sample `N` independent still photos (zero-shot or with labeled reference anchors) from public datasets (species/birds, plant leaf disease, pollen, microfossils, histopathology, OCT, endoscopy benign/malignant, cell fluorescence/protein localization, sea-state grading, or industrial defect/SEM segmentation)—even when wrapped with auxiliary per-image geometry/centroid/area summary statistics—where per-item frontier accuracy is already high (`>= 75%`) and `reward = 0` stems primarily from all-N exact-match stacking (`p^N`) or tight uncalibrated segmentation-mask area tolerances without a genuine cross-image geometric, 3D, or physical bottleneck. *(Hard fine-grained CV/microscopy tasks where both traditional ML and frontier models genuinely struggle remain eligible for human review.)*
3. **Prior or complexity shortcuts:** Solvable via domain priors or salient complexity disparity rather than genuine visual inference (e.g., visually obvious class contrasts, unequal origami crease density, or inferring contact points from full ball trajectories).
4. **Pseudo hyper-capacity & independent batch stacking:** Too few targets or salient color/appearance cues (e.g., tracking 6–9 distinctly colored balls), OR disguising **independent batch stacking** / **public-benchmark train/test collages** as Hyper-Capacity. Large `N` is fully legitimate in **True Hyper-Capacity**, where all elements are globally coupled within one physical, combinatorial, or topological system so every decision constrains the others (e.g., jigsaw puzzle reconstruction `game-jigsaw-reconstruct-001`, 52-card / 136-tile shuffle, occluded sliding puzzle, or coupled multi-point non-rigid tracking) and cannot be decomposed into independent mini-items. Bundling a small batch of independent items solely to keep random-guess chance `< 5%` (§4.2) is valid only when each individual item already poses a genuine superhuman visual bottleneck.
5. **Solved by generic classical CV / ML templates (boundary on tool use):**
   - **Allowed & encouraged:** Using OpenCV/NumPy/SciPy as a *visual instrument* (frame extraction, contrast enhancement, alignment, FFT, or physics fitting) to inspect superhuman details is completely legitimate.
   - **Not accepted:** Tasks solvable end-to-end to `reward = 1` across broad, untuned parameters by generic classical CV or tabular ML pipelines (e.g., background subtraction or RGB/HSV color thresholding + connected components + Hungarian matching, standard SIFT/ORB/optical-flow tracking, single-image 2D FFT argmax, simple periodic peak counting, template matching or pre-segmented 1-bit binary mask inputs, small `N!` brute-force permutation search, JPEG ELA double-compression detectors, or local patch features + RF/KNN/SVM/Ridge regression) without genuine visual or physical understanding.
   - **Middle ground (bespoke physics/signal modeling scripts, e.g., rPPG or photometric inversion):** Even when a custom `cv2`/`numpy`/`scipy` script derived from domain physics can solve the task, it is accepted **only if** (a) samples are **not cherry-picked / reverse-filtered** or co-calibrated by reference-script error, and (b) flagship frontier models with code execution still clearly fail (`reward = 0`). During final release curation, such scriptable tasks rank lower in priority than tasks that fundamentally require visual perception/reasoning and cannot be reduced to a short standalone script.

### 2.2 Frontier Model Self-Evaluation

- **Self-evaluation requirement:** Run **at least 1 mainstream frontier model** (not restricted to a single vendor or effort tier—GPT, Claude, Gemini, Qwen, etc. all qualify) inside an **airgapped agent/coding harness with code execution enabled** (e.g., `harbor run --agent codex / claude-code`, local Codex CLI / Claude Code, or an equivalent tool-enabled Python agent loop, `web_search = 0`)—not a bare single-turn chat API call without code execution. Report the model name, harness & code-execution status, airgapped status (`web_search = 0`), outcome, and a brief analysis in the PR description or `authoring/`. For **multi-item or N-image classification/batch tasks**, you **must** disclose per-item accuracy / failure breakdown (e.g., `X/N` correct), not only aggregate `reward = 0`.
- **Failure encouraged, high-quality passes still welcome:** Demonstrating a genuine visual or physical reasoning failure (`reward = 0`) is strongly encouraged. However, if the tested model solves the task and the author still believes the task is high-quality with a meaningful visual bottleneck, **feel free to submit the PR with a brief rationale**—maintainers and reviewers will evaluate it carefully rather than auto-rejecting on a single pass.

### 2.3 Clean Output Design & Avoiding Artificial Difficulty

Task difficulty must stem from the core visual or physical bottleneck—not from fragile output formatting, bloated schemas, mental-calculator pixel arithmetic, or stacking near-100% per-item accuracy until a single slip triggers `reward = 0`:

1. **Avoid "99/100" independent all-or-nothing stacking:** Large `N` is welcome when elements are globally coupled (e.g., jigsaw puzzle reconstruction or multi-step coupled tracking, §2.1 #4), and small independent batches are fine to keep random-guess chance `< 5%` (§4.2). However, stacking dozens or hundreds of **mutually independent** per-image or per-item judgments when a frontier model already achieves **`>= 90%` per-item accuracy** (e.g., `199/200`, `127/128`, `53/54`, `29/30`) so that `reward = 0` comes purely from product-rule attrition (`p^N`) on 1–2 isolated slips indicates the visual bottleneck is nearly solved. Redesign the core visual or physical challenge rather than inflating batch size `N`.
2. **Minimal, focused output schema:** Keep `answer.json` lean (typically **1–5 core fields** directly representing the target visual/physical quantity, or a clean per-item map for multi-item tasks). Do **not** pile on 10+ heterogeneous derived summary fields (redundant counts, means, medians, top-k rankings, or bookkeeping summaries) whose primary effect is inflating schema/aggregation failure rates.
3. **No free-text phrase fields with manual synonym lists:** Do **not** ask models to produce open natural-language phrases (e.g., free-form object or part descriptions) graded by hand-enumerated alias lists—any missing phrasing causes a brittle false `0`. Use closed-set enumerations, predefined candidate vocabularies, numbers, coordinates, or unique symbols instead. Verbatim text matching is allowed **only** when ground truth itself is a unique canonical source text (e.g., lipreading or historical-script/cipher transcription), normalizing only physically indistinguishable equivalences (case, punctuation, homophones, or glyph variants) rather than open semantic synonyms.
4. **Visual bottleneck vs. mental-calculator / artificial-crop & tolerance traps:** Avoid creating artificial difficulty by taking a human-obvious image, artificially cropping/rotating it, and forcing out-of-frame pixel-coordinate or homography regression (where humans fail only because brains are not calculators), or pure synthetic 3D CAD point-picking divorced from real sensing. Likewise, avoid rigid formatting quirks unrelated to visual perception and uncalibrated razor-thin numerical or mask-area tolerances (e.g., an arbitrary `<= 4%` area tolerance with no ground-truth calibration justification) that fail visually correct solutions.

---

## 3. Theoretical Solvability & Objective Ground Truth

### 3.1 Well-Posedness & Objective Ground Truth

- **Ideal-observer standard:** Under strictly airgapped execution with no web search or external memory, the files in `/workspace/` and `instruction.md` must contain sufficient, unambiguous information for a deterministic inference chain to uniquely recover ground truth (or fall within a physically justified tolerance).
- **Objective ground truth & media provenance:** Ground truth must originate from independent objective measurements or complete raw records (physical sensors, official scores, unedited post-cut reveals, calibrated instruments, or authoritative clinical/scientific gold standards). Subjective visual estimates and LLM pseudo-labels are not accepted. **Real-world captures and real scientific/instrument recordings are strongly preferred and encouraged**; controlled physical or psychophysical simulations (such as `phys-tempnoise-read-001`) are not banned outright, but are discussed and evaluated individually during review (include generation scripts and physical justification in `authoring/`).

### 3.2 Mandatory PR Section: Solvability Reason

Authors must state the closed inference chain in **3–4 sentences** in the PR description (vague statements such as "obvious upon close inspection" are not accepted; offline visualization scripts or keyframe evidence in `authoring/` are strongly encouraged):

1. **Information source:** Exact frames, spatial regions, or frequency bands carrying the decisive visual or audiovisual cue;
2. **Extraction & derivation:** Signal processing, geometric projection, physical constraint, or state-transition rule used to derive the answer;
3. **Uniqueness & tolerance:** Basis for uniqueness, and for continuous quantities why the pass tolerance exceeds the minimum observation error imposed by resolution and frame rate.

**How to check uniqueness.** Start with the quantity the grader checks. Two histories that imply the same answer are harmless. For a plausible alternative that would change the answer, identify an observation available to the solver that rules it out. If a crop, threshold or alignment determines the result, explain how to choose it without the key and check a reasonable variation. A reversal warrants investigation. It does not by itself prove ambiguity. Replaying a stored answer through the oracle checks the grader but supplies no evidence that the inputs distinguish the alternatives.

**Worked example (illustrative).** A fixed 25 fps camera records a vehicle crossing two gates 125 frame intervals apart, with the same axle used for timing and only the crossings visible. The vehicle moves forward on a straight track, the surveyed distance is 100.0 ± 0.2 m and each crossing time is known to within half a frame. The average speed is 20 m/s, with bounds of 99.8 × 25 / 126 to 100.2 × 25 / 124 m/s (about 19.80–20.20), so even a further 0.03 m/s of reference uncertainty fits a ±0.25 m/s tolerance. At nominal values, both a constant 20 m/s and uniform acceleration from 15 to 25 m/s fit the two timings, so those timings alone cannot establish the instantaneous speed at either gate.

### 3.3 Valid Examples (Closed Inference Chain)

- **Facial video heart-rate estimation (rPPG):** 60 fps subtle periodic RGB skin variations -> track cheek ROI, extract green-channel / chrominance sequence, bandpass filter (0.7–3.5 Hz) to suppress head motion, interpolate spectral peak -> dominant frequency uniquely yields heart rate with ~1 bpm error over a 9 s window, well within the ±3 bpm tolerance against chest-strap ground truth.
- **First-person speed estimation with physical scale anchors:** Visible standard rail gauge or known vehicle width, 100 m / 150 m distance boards (or calibrated reference segments), and exact FPS -> closes global scale ambiguity, track frame-by-frame displacement to differentiate instantaneous speed -> observation error well below ±5% tolerance.

### 3.4 Unsolvable Anti-Patterns & Redesign Directions (Not Accepted)

- **Chaotic fully occluded multi-body acoustic inference** (e.g., predicting final die faces inside an opaque shaken cup): Symmetric rigid bodies under chaotic collisions cannot be inverted uniquely from audio alone. **Redesign:** Use a transparent container or unoccluded high-speed visual state tracking (`II. Hyper-Capacity`).
- **Aliased low-FPS offline audio retrieval** (e.g., identifying a song and 0.5 s timestamp offline from 29 fps water ripples): Nyquist limit at 29 fps is 14.5 Hz, losing primary audio frequencies to aliasing. **Redesign:** Convert to closed-set 1-to-1 cross-modal matching between 6–8 silent clips and shuffled candidate audio via low-frequency energy envelope cross-correlation.
- **Uncalibrated monocular metric depth** (e.g., estimating ±0.3 cm distance from desktop defocus without scale anchors or camera intrinsics): Monocular scale and optical defocus are mathematically underdetermined. **Redesign:** Rectify viewpoint, provide focal length/aperture/sensor parameters plus at least one known physical anchor, and set tolerances consistent with depth-of-field limits.
- **Fully occluded actuator decoding** (e.g., decoding typed text from the back of an opaque phone case where thumbs are completely hidden): Irreversible many-to-one mapping. **Redesign:** Capture a side or top view hiding only screen content while keeping finger trajectories and actuation observable.
- **Post-hoc pixel-line fitting without physical calibration (pseudo-solvability)** (e.g., judging an absolute physical height rule from uncalibrated half-body clips with no ground/scale ruler by fitting per-venue pixel lines backward from referee rulings): An airgapped ideal observer cannot uniquely determine the absolute decision boundary from the scene alone. **Redesign:** Include calibrated fixed-camera geometry and a visible physical scale anchor (e.g., full court/net/ruler reference) so the threshold follows deterministically from optics.

---

## 4. Anti-Cheat & Verifier Rigor

### 4.1 Zero Leakage & Non-Visual Shortcut Prevention

- **Media sanitization:** Remove subtitles, watermarks, instrument/counter readouts, post-cut answer reveals, EXIF/GPS metadata, and answer-bearing filenames.
- **Zero-hint prompt, metadata, & single-modality shortcut checks:** Use synthetic placeholders in `instruction.md` examples—never real ground-truth values. Randomly shuffle multi-item label orders so no cyclic, alternating, or example-aligned pattern can score credit without inspecting media. Confirm that **all** of the following non-target shortcuts score `0`: (a) a blind prompt-only baseline, (b) a **non-visual metadata-only baseline** (reading `instruction.md` plus any auxiliary `/workspace/*.json`, `*.csv`, or `*.txt` coordinates/bounding boxes/timestamps without opening media), (c) on `audio_visual` tasks, **audio-only and container/AAC packet-size baselines**, and (d) on image forensics/tampering tasks, **double-compression / JPEG ELA baselines**.
- **Airgapped independence & anti-memorization:** Evaluation runs strictly airgapped (`web_search = 0`). De-identified academic clips from public platforms (`YouTube` / `Bilibili`) are permitted, provided the task cannot be solved from **pretraining memorization** alone (e.g., viral video endings, iconic landmarks, celebrities, or well-known music catalogs) without genuine visual/audiovisual inference.

### 4.2 Low Random-Guess Baseline

- Discrete tasks must maintain a random-guess pass probability **`< 5%`**. When per-item option space is small (e.g., binary, 4-class, 1-of-6), bundle multiple independent sub-items under strict all-correct grading.

### 4.3 Verifier Robustness

- **Strict binary scoring `{0, 1}`:** Discrete, multi-item, bijection, and transcription tasks require exact all-items match (case/punctuation normalization may be explicitly declared for transcriptions, with exact word match). Continuous tasks use physically justified tolerances. Every rule in `tests/evaluate.py` must match `instruction.md` verbatim.
- **Robustness requirements:**
  1. **Crash-free malformed & strict JSON handling (required; verified automatically by CI on new tasks):** Missing files, empty files, invalid JSON, missing fields, wrong root/field types, `null`, non-standard `NaN`/`Infinity`/`-Infinity` constants (`parse_constant`), and duplicate JSON object keys (`object_pairs_hook`) must exit `0` and write `reward = 0`. *(Frozen `v0.1` tasks are exempted from duplicate-key CI enforcement unless explicitly hardened.)*
  2. **Additional edge-case hygiene (strongly recommended; advisory during pre-screen):** Exact bijection key-set checks, rejecting whitespace-colliding JSON keys, and avoiding pre-threshold `round()` or float drift on exact inclusive (`<=` / `>=`) boundaries.

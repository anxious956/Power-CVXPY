# Power-CVXPY

**Auxiliary-signal fault detection in inverter-dominated grids: design, simulation, detection, hardware.**

NJIT Electrical and Computer Engineering, 2026–27. Supervised by **Prof. Joshua A. Taylor as
independent research** (agreed at the meeting of 6 Oct 2026). It is not the ECE 414 senior design
project, which is separate. Builds on Taylor's NSF project *Auxiliary Signal-Based Fault Detection in
Inverter-Dominated Power Systems* (NSF 2411925, with A. Domínguez-García, UIUC).

## The problem in one paragraph

A protective relay decides "there is a fault, open the breaker." For a century it did so by watching for a large current, because synchronous generators push 5 to 7 times rated current into a fault. Solar, wind and batteries connect through inverters, and inverters cap their fault current at roughly 1.1 to 1.2 pu. In an inverter-heavy grid a fault can look almost like normal load, and conventional relays misoperate.

## Taylor's idea, and what we add

Taylor and Domínguez-García (2025, 2026) model every unknown the relay faces (fault location, fault resistance, remote-end current, measurement noise) as a bounded set, compute the full region of measurements a fault can produce, and, when that region overlaps normal operation, have the inverter inject a small **auxiliary signal** (negative-sequence current) chosen by convex optimization to be as small as possible while guaranteeing separation. Their papers are analytical. Their conclusions name EMT-simulation evaluation as the next step.

This repository is that next step. It has moved since September, because the measurements moved
it: what changed and why is in [docs/PLAN.md](docs/PLAN.md) §1; the September results, with their
corrections, are kept in [archive/README.md](archive/README.md); the verdict on every claim ever made
here is the register in [REVIEW.md](REVIEW.md) §7.

**The question now:** where does a designed auxiliary signal earn its cost, and where does a passive
element, a channel or a grid-code requirement do the job instead? Four candidate uses were
screened on an inverter-rich grid in early October (table below, **no injected data**). Since then
the signal has been **injected in PSCAD** on our own two- and three-bus grids, and the answer so far
is the same in both finished studies: **δ buys the worst-case guarantee, not the detection or the decision**
(step 3, [docs/STEP3.md](docs/STEP3.md); the I₂ case, [docs/I2_DIRECTION.md](docs/I2_DIRECTION.md);
longer lines in progress, [docs/LONG_LINES.md](docs/LONG_LINES.md)). *[31 Oct 2026: the longer-lines
study is done and gives the same answer up to 2× line length on the three-bus network, REVIEW rows 66–68.]*
The screening table is kept as
it was written, with the register rows that narrowed it:

| Candidate use for an injected signal | What the screening found (no injected data, see below) | Register row |
|---|---|---|
| Zone-1 **reach**: make in-zone faults separable from faults past the remote bus | **Not supported in the static model.** A δ the inverter can supply (0.4 pu) adds 2–4 points of separability; the inverter's whole current adds 8–13; longer lines help the passive measurement more. *[19 Oct 2026: still the reach result. The longer-line **detection** question is being tested with δ injected on the three-bus grid, [docs/LONG_LINES.md](docs/LONG_LINES.md): the deck's claim does not hold up to 2× on that network (static model, Q2/Q3 pending).]* *[31 Oct 2026: Q2 and Q3 done, the verdict unchanged and checked in EMT with δ injected at the nominal point, rows 66–68.]* | 42, 47, 66–68 |
| **Direction** at inverter buses | **Not needed in the EMT data (no injection).** Passive superimposed-quantity elements settle it in the first cycle, forward and reverse, for unbalanced and three-phase faults | 44 |
| Direction when inverters **suppress negative sequence** | **In the static model, a current is needed, but a V2-referenced one** (IEEE 2800), not a δ fixed in advance — which failed at all 48 magnitudes and angles tried. *[19 Oct 2026: tested in EMT with δ injected, [docs/I2_DIRECTION.md](docs/I2_DIRECTION.md), rows 56–59: suppression breaks direction only when nearly all load behind the relay is inverter-interfaced; IEEE 2800 restores it; a designed δ certifies direction for the set test and does not repair the conventional element.]* | 46, 56–59 |
| Telling a remote **inverter trip** from a fault | **No injection can help** (EMT data, no injection, plus the static model); the tripping inverter is the only source on its feeder. The remedy is an inverter-status channel | 45 |

> **[19 Oct 2026: the box below was true until 16 Oct 2026 and is kept for the record; superseded by
> REVIEW.md §7 rows 51–59.]** Since 16 Oct the designed signal has been injected in PSCAD: the step-3 detection study (two-frame design
> point 1.12 pu at 225°, ρ = 0.1, about 93 % of the inverter, holds in EMT; under realistic noise every
> detector, 50N included, detected the pilot's 20 hard-set scenarios (R_f ≤ 40 Ω) without δ, while the
> worst-case guarantee on hard A-G needs δ; REVIEW.md rows 51–55), the I₂-suppression direction study
> (rows 56–59) and the longer-lines study (in progress). No public EMT dataset contains an injected
> signal; ours do.
>
> **What none of this is.** No result in this repository comes from data with an injected signal.
> No public EMT dataset contains one, and we have not simulated one yet. The reach and longer-line
> verdicts come from a **static sequence model** of the feeder (optimistic for δ: each fault gets its
> best δ angle); the direction and inverter-trip verdicts come from EMT data **without** injection,
> plus the same static model. They say where a δ is unlikely to be needed. They do **not** say a δ
> fails, because that has not been tested. The EMT study with δ injected is what tests it.

## What we told Prof. Taylor, what he asked for, and what we owe him

Presented 6 Oct 2026 (`Taylor_meeting_v4.pptx`, kept out of the repository). Prof. Taylor supervises
the work; **both halves of it are ours: the convex design in CVXPY and the EMT evaluation.**

What the deck told him:

1. On a strong 110 kV grid a learned single-ended detector catches 95–99 % of in-zone faults at zero
   false trips; on the inverter-rich 20 kV feeder **nothing single-ended finds the zone boundary**
   (≤ 16 %), and only two-ended schemes, which need a channel, hold. *(EMT data, no injection.)*
2. In a **static model** of that feeder, a δ the inverter can afford barely separates in-zone from
   just-beyond faults (they are 0.3–0.6 Ω apart, so δ moves both almost equally, as his Theorem 1
   predicts); in the EMT data, direction was settled without a signal, and an inverter trip needs a
   channel. **None of this was measured with δ injected**; the deck's slide carries the same caveat.
3. **The room left for his method:** inverters that suppress negative sequence, longer lines, and
   grid-forming systems, and we asked to test it there.

**What he asked for after the deck:** he arranged the PSCAD licence, and asked us to **learn PSCAD**
(he does not use it himself) and to **study how inverters work**: their control, current limiting,
grid-following versus grid-forming behaviour. That is the immediate work; see [docs/PLAN.md](docs/PLAN.md) §5.
*[19 Oct 2026: done. PSCAD is driven from Python on our own grids with an inverter we built; steps 1–3
of the deck followed ([docs/PLAN.md](docs/PLAN.md) §3–§5).]*

What we committed to, and where it stands:

| Promised | Status |
|---|---|
| A model test with **I₂-suppressing inverters** | **Done in the static model** ([PR #27](https://github.com/anxious956/Power-CVXPY/pull/27)). Direction fails there; a **V2-referenced** current with gain at small V2 (IEEE 2800) repairs it, a δ fixed in advance in the inverter's frame did not at any of 48 magnitudes and angles. Not yet checked in EMT. *[19 Oct 2026: **done in EMT with δ injected** ([docs/I2_DIRECTION.md](docs/I2_DIRECTION.md), PRs #57, #58, rows 56–59): suppression breaks direction only as the inverter-interfaced share of the load behind the relay → 1; IEEE 2800 restores it in both control designs; a designed δ (0.20 pu structured tier; 0.98 pu box tier, costing 46 % of the inverter's normal output) certifies direction for the set test in 50/50 runs and does not fix the conventional element.]* |
| **Longer lines**, where we expected δ to separate more strongly | **Done in the static model (coarse), and it narrowed our own claim**: up to 3× line length, separability without δ rises 12–35 points while an affordable δ adds 1–11. He should hear this, because the deck offered it as a reason for optimism. Not yet checked in EMT. *[19 Oct 2026: the **detection** question is in progress on the three-bus grid with δ injected ([docs/LONG_LINES.md](docs/LONG_LINES.md)): the base network's load flow limits the length factor to 1–2×, and on the registered criterion the claim does not hold up to 2× there — static model, Q2/Q3 pending.]* *[31 Oct 2026: **done, EMT with δ injected at the nominal point** ([docs/LONG_LINES.md](docs/LONG_LINES.md), rows 66–68). **Not supported up to 2× on this network, both tiers**: the conventional incremental element misses none of the 48 hard cases at any length, so δ has no detection gap to fill. The designed δ grows with the line (structured tier 0 → 0.06 → 0.48 pu; the box tier leaves the 1.14 pu cap from 1.5×) and holds in EMT where it exists. A longer range needs a second network with a stiffer source or lighter loads.]* |
| **An EMT study with δ injected**, ideally on his 14-bus grid-forming model | **Open, and the one that can actually test the method.** It is the critical path, after the PSCAD and inverter groundwork above ([docs/PSCAD.md](docs/PSCAD.md)). *[19 Oct 2026: **done on our own three-bus grid**: step 3 ([docs/STEP3.md](docs/STEP3.md), PRs #44, #56) and the I₂ study above. The 14-bus grid-forming model remains the open scenario.]* |

The four questions put to him in the deck are restated, with what we have learned since, in
[docs/PLAN.md](docs/PLAN.md) §7.

| # | Part | Status | Owner |
|---|------|--------|-------|
| 1 | **Design tool** | Largely done in the TAC25 formulation: current limit inside the problem, margin, sound source set, global solve ([results/DESIGN.md](results/DESIGN.md); limit-row sign error corrected 16 Oct, REVIEW.md row 49). Open: multi-bus aggregation, limiter type in the uncertainty set. *[19 Oct: **done** — the multi-bus tool `src/network.py` (PR #38, [results/MULTIBUS.md](results/MULTIBUS.md)) and the two-frame model `src/frames.py` with the inverter's own V1 frame and the δ-priority limiter inside ([results/FRAMES.md](results/FRAMES.md)).]* | Asmar Hasanova |
| 2 | **Simulation** | **Critical path.** PSCAD 5.0.1 Educational, driven from Python and connected to our relay code. An inverter that injects a designed negative-sequence δ is built and verified ([results/PSCAD_INVERTER.md](results/PSCAD_INVERTER.md)); next, the grid around it. *[19 Oct: **done** — any radial network built and run in PSCAD from a spec (`src/pscad_network.py`, fast mode), the designed δ injected in the inverter's own frame, about 2 000 run folders so far across steps 2–3 and the I₂ study.]* | Asmar Hasanova |
| 3 | **Detection** | Done on four grids with one protocol: conventional ladder, sequence-trajectory CNN, engineered features, re-implemented Hasan et al. (2026) SVM. Open: an IBR-appropriate ladder rung, MMKF. *[19 Oct: **step 3 done** on the EMT data with δ injected ([docs/STEP3.md](docs/STEP3.md), [results/STEP3_PILOT.md](results/STEP3_PILOT.md)): the set test D1, incremental 50N/50Q, the multiple-model test D2 (Pirani et al., at the relay) and the CNN; every one detected the pilot's 20 hard-set scenarios (R_f ≤ 40 Ω) without δ under realistic noise; δ buys the worst-case guarantee.]* | Asmar Hasanova |
| 4 | **Embedded** | Open: 87 µs on the laptop, no board, no causal end-to-end protocol | TBD |

## Where things stand (19 Oct 2026)

Every line below says what kind of data it comes from. The rows marked **δ injected** come from PSCAD
with the designed signal injected by our own inverter model; the others from EMT benchmark data
without injection, or from the static model.

| Area | Current result | Data | Details |
|---|---|---|---|
| **Step 3: detection with δ injected** | The two-frame design (the inverter's own V1 frame, the relay's memory frame, the δ-priority current limit inside): **design point 1.12 pu at 225°, ρ = 0.1, about 93 % of the inverter**, with a PLL-like reference filter (15 Hz) and a mimic filter at the relay; it holds in EMT at its witnesses, window edges, random inception and all 48 cases. Four detectors on the same chain (D1 set test, D0 incremental 50N/50Q, D2 multiple-model, D3 CNN): **with realistic noise every one, 50N included, detected the pilot's 20 hard-set scenarios (R_f ≤ 40 Ω) without δ**; the signal buys only the worst-case guarantee (hard A-G 33 % → 100 % at ¾ δ*), and its price is set by instrument accuracy (free at near-nominal, about 93 % at protection-class errors) | EMT, PSCAD, δ injected | [docs/STEP3.md](docs/STEP3.md), [results/FRAMES.md](results/FRAMES.md), [results/STEP3_PILOT.md](results/STEP3_PILOT.md); REVIEW.md rows 51–53 |
| High fault resistance | The design certifies ground-fault detection to 160 Ω in EMT; whether incremental 50N fails first depends on its pickup (crossover about 115 / 160 / 250 Ω at 0.20 / 0.15 / 0.10 pu); a 0.2 pu load step is a certain false alarm at that design | static model + EMT, δ injected | [results/HIGHR.md](results/HIGHR.md); rows 54–55 |
| Inverter-fed relay end | 59N / 50N / 50Q still detect without δ; only selectivity (T2) is open | static model | [results/IBR_GRID_SCREEN.md](results/IBR_GRID_SCREEN.md) |
| **I₂-suppressing inverter: direction** | Suppression breaks direction at the inverter's relay **only as the inverter-interfaced share of the load behind it → 1** (80 % of forward faults lost with grid-side control, 68 % with converter-side; reverse never misdirected); **IEEE 2800's V2-referenced current restores direction** in both; a designed δ (0.20 pu structured tier, free in I1; 0.98 pu box tier, displacing 46 % of the inverter's normal output) **certifies direction for the set test in 50/50 runs and does not fix the conventional element** (0.44 / 0.96 forward misdirected). δ buys the guarantee, not the decision | static model + EMT, PSCAD, δ injected | [docs/I2_DIRECTION.md](docs/I2_DIRECTION.md); rows 56–59 |
| **Longer lines: detection** (in progress) | The base network's load flow limits the length factor to 1–2× (loads keep ≥ 75 % of their power). On the registered criterion the deck's claim **does not hold for detection up to 2× on this network**: the conventional element misses 0 of 48 at 1, 1.5 and 2×, while the δ = 0 set design gets harder (7 → 11 → 14 guaranteed misses under the box tier). δ*(length), margin, price and the EMT halves pending | static model; Q2/Q3 pending | [docs/LONG_LINES.md](docs/LONG_LINES.md) |
| **The NREL / KIUC system** (Prof. Taylor's link, 20 Oct; under review) | On the 57.1 kV line of NREL/TP-5D00-94430, with our inverter: **the report's finding reproduces at both relays, static and EMT** (negative-sequence elements never enabled with I2 suppressed, right on every case with the IEEE 2800 law); IEEE 2800-style reactive-current support restores our positive-sequence incremental element under suppression on every case at a quarter output, on ground faults only at full output, with no wrong-way decision at the grid-end relay; **the set test, with the design's sets, needs neither the IEEE 2800 law nor δ there** (static design, EMT at the nominal point, clean runs, FRT off; δ* = 0; in EMT it detects and gives direction on every case where both conventional elements decide nothing) | static model + EMT, PSCAD, 195 runs | [docs/KIUC.md](docs/KIUC.md); REVIEW.md rows 60–65 |
| Design tool | The TAC25 formulation: the current limit inside the problem, a margin in measurement units, a sound source set, a global solve. On the two-bus model only | static model | [results/DESIGN.md](results/DESIGN.md) |
| Detection, synchronous-dominated grid | A single-ended sequence-trajectory CNN covers 94.6–99.4 % of in-zone faults at relay A with 0–3 of 2,888 off-line trips; relay B is unstable (45–77 %). A settable quadrilateral covers 5–10 % | EMT, EvEMTBench adapt_grid TestGrid 110 kV, no injection | [results/ADAPTGRID.md](results/ADAPTGRID.md) |
| Detection, inverter-rich feeder | No single-ended detector exceeds 15.8 % at zero false trips; two-ended 67N/67Q schemes reach 75–82 % with a channel | EMT, EvEMTBench CIGRE MV 20 kV, no injection | [results/CIGREMV.md](results/CIGREMV.md) |
| **Multi-bus design tool (step 1)** | `src/network.py`: any network of buses, lines, sources, inverters and loads; Minkowski aggregation of the uncertainty sets; the reviewed design on it. Reproduces the two- and three-bus models exactly; `src/pscad_network.py` builds it in PSCAD if radial or of uniform z0/z1. On a three-bus network with an adjacent line: 8 of 48 cases need a signal (0.90 pu with margin), at the cost of curtailing the inverter's normal output to ≤ 0.46 pu; in 128 PSCAD runs, each started at its worst realisation, the EMT system separates all 48 with the margin and keeps normal operation in its set for a δ-priority limiter, but the runs leave the design's realisation once the fault starts (δ turns up to 29°), so this is not a case-by-case check of the design; with a limiter scaling both, 8 corners give a certain false alarm (REVIEW.md row 50). *[Absolute-frame design; superseded by the two-frame design point above, row 51.]* | static model + EMT, PSCAD, δ injected | [results/MULTIBUS.md](results/MULTIBUS.md) |
| **TAC25 design (limit inside) in EMT** | The reviewed design with the current limit inside the problem, 0.38 pu with a 10 % margin, tested on 124 PSCAD runs: every fault case separated with its margin, and normal operation stays inside the normal set at all 16 corners, for an inverter that keeps δ and cuts I1. Not for one that scales both. Building the test exposed a **sign error in the design code's limit rows**: with it fixed, the limit inside no longer halves δ (REVIEW.md row 49) | EMT, PSCAD, δ injected, both limiter types | [results/PSCAD_TAC25.md](results/PSCAD_TAC25.md) |
| **All cases and corners** | 124 PSCAD runs: with a 10 % margin (δ = 0.34 pu) every fault case is separated at its worst realisation and the two hard cases at all 16 corners. But where the inverter's 1.2 pu limiter cuts δ (8 of 16 corners), normal operation leaves the design's normal set: the design must contain the current limit, and a margin makes false alarms more likely | EMT, PSCAD, δ injected, limiter active | [results/PSCAD_DELTA_SWEEP.md](results/PSCAD_DELTA_SWEEP.md) |
| **Designed δ injected in EMT** | First test of the method with the signal injected: on the design tool's two-bus circuit, the 2 fault cases it cannot separate at δ = 0 (A-G 75 %, 95 %, 40 Ω) are reproduced in PSCAD at the tool's worst-case realisation: not separated without δ (1.93, 1.80 ε), **separated with the designed 0.18 pu** (2.18, 2.05 ε; threshold 2), normal operation stays inside the normal set. EMT and design agree to 1e-5 pu. Margins thin by construction | EMT, PSCAD, our own model, δ injected | [results/PSCAD_DELTA_TEST.md](results/PSCAD_DELTA_TEST.md) |
| Design circuit in EMT | The design tool's two-bus circuit built in PSCAD around that inverter; relay phasors match the design model to 0.000 pu before the fault and 0.001–0.016 pu during A-G and B-C faults, so design and simulation describe the same circuit | EMT, PSCAD, our own model, no δ yet | [results/PSCAD_TWOBUS.md](results/PSCAD_TWOBUS.md) |
| Injecting inverter | An averaged grid-following inverter in PSCAD with three negative-sequence modes (suppressed, V2-referenced, a designed δ) and a 1.2 pu limit, built from Python and verified to inject what it is told: δ = 0.1 pu at +90° measured as 0.1000 pu at +89.5° | EMT, PSCAD, our own model, no fault yet | [results/PSCAD_INVERTER.md](results/PSCAD_INVERTER.md) |
| Where δ could help | The four screened uses in the table above | static model, and EMT without injection | [results/CIGREMV.md](results/CIGREMV.md) §3 |
| Evaluation pitfalls | Noise-free benchmark records leak the zone label through the pre-fault waveform; zero-phase resampling leaks the fault ~1 ms backwards; sibling simulations leak across folds | EMT, EvEMTBench | [REVIEW.md](REVIEW.md), [archive/results/REAL_ML.md](archive/results/REAL_ML.md) |
| PSCAD | Driven from Python, output through the same relay code. Three shipped relay cases, 42 decisions, all right (direction, loop selection, zone 1). The fault point swept across 50–98 % of a 100 km line: the A-G loop reads every bolted point within +0.3 %; through 10 Ω remote infeed makes it underreach by 6–12 points. A selector defect reported on 15–16 Oct was an artefact of our own phasor windows and is withdrawn (REVIEW.md row 48) | EMT, PSCAD examples, no inverter | [results/PSCAD_FIRST.md](results/PSCAD_FIRST.md) |

## Quick start

```bash
git clone https://github.com/anxious956/Power-CVXPY.git
cd Power-CVXPY
pip install -r requirements.txt
python src/aux_signal_toy.py weak_sg        # design tool on the two-bus model, ~40 s, no GPU
python src/zone_detect.py --quick           # in-zone vs out-of-zone on the synthetic three-bus model
```

The real-data runs need the EvEMTBench archives in `data/` (git-ignored; see `src/evemt.py`). The PSCAD
runs need PSCAD with its own Python and `mhi.pscad`; see [docs/PSCAD.md](docs/PSCAD.md):

```bash
"C:/Program Files/Python37/python.exe" src/pscad_sweep.py <work_dir> case1 "Fault location" 1 2 3 4
python src/pscad_table.py <work_dir>/runs "case1_Fault_location=*" case1 --ends 1:LINE1 2:LINE1
```

## Repository layout

```
src/        aux_model.py      two-bus sequence model, zonotope sets, LP separation test, presets
            aux_signal_toy.py grid search + Farkas-dual optimization + figure
            sweep_delta0.py   which regimes need a signal at all
            waveforms.py      time-domain relay waveforms from the same circuit, with confusers
            detect.py         detector comparison, fault vs load
            zone_model.py     three-bus model: protected line, adjacent line, remote infeed
            zone_detect.py    detector comparison, in-zone vs out-of-zone (synthetic)
            evemt.py          EvEMTBench loader: reads the .tar.gz without unpacking, caches
            real_zone.py      in-zone vs out-of-zone on real EMT data (doubleline, testgrid_A, testgrid_B)
            real_ml.py        fair ML vs zone-1 rule: causal windows, noise, cross-relay, two stages
            dataset_facts.py  dataset fact sheet: labels, factorial structure, sibling leakage, units
            build_adaptgrid_cache.py, build_cigremv_cache.py  one streaming pass over an archive into data/
            torch_det.py      the sequence-trajectory CNN used by the real-data runs
            pscad_io.py       PSCAD output and line-constants reader
            pscad_sweep.py, pscad_location_sweep.py  drive PSCAD from Python (sliders, fault point)
            pscad_check.py, pscad_table.py           the distance element on PSCAD runs
            pscad_inverter.py, pscad_inverter_check.py  the averaged inverter with a settable I2, and its check
            pscad_twobus.py, pscad_twobus_check.py      the design tool's two-bus circuit in PSCAD, and the comparison
            pscad_delta_test.py                         the designed δ against the normal set, from EMT
            pscad_delta_design.py, pscad_twobus_fast.py, pscad_delta_sweep.py  the full sweep: design, fast runs, analysis
            pscad_tac25_design.py, pscad_tac25_sweep.py  the same for the TAC25 design
            network.py        the multi-bus design tool (any network; Minkowski aggregation; design, witnesses)
            pscad_network.py, pscad_network_check.py, network_delta_test.py  any network in PSCAD; check; EMT test
src/review/ the review's experiments, one script per finding (h*.py, n2_*.py, q*_*.py), the
            conventional ladder and settings (ladder.py, setting_study.py, elements_fixed.py),
            grouped CV with keyed checkpoints (zone_cv.py, common.py), the design-tool re-derivation
            (wp1_*.py, tac25_*.py) and the adapt_grid runs (adaptgrid_*.py)
tests/      pytest suites for the real-data pipeline, the synthetic pipeline, WP1 and TAC25
results/    DESIGN.md    the design tool in the TAC25 formulation: certificate, soft limit,
                         structured error set, IEEE 2800 negative-sequence path
            DATASET_FACTS.md  fact sheet of the benchmark EMT data
            ADAPTGRID.md, ADAPTGRID_FACTS.md  the zone task on adapt_grid-TestGrid110kV (varied
                              loading and grounding, continuous R_f), at a zero-false-trip threshold
            CIGREMV.md, CIGREMV_FACTS.md      the same on the inverter-rich CIGRE MV 20 kV feeder, with
                              inverter-aware settings, boundary diagnostics and inverter headroom
            PSCAD_FIRST.md    the first PSCAD runs through our relay code; pscad/ holds their tables
            PSCAD_INVERTER.md the inverter that injects a designed δ, and its verification
            PSCAD_TWOBUS.md   the design tool's circuit in PSCAD, checked against the design model
            PSCAD_DELTA_TEST.md  the designed δ injected in EMT at the worst-case realisation
            PSCAD_DELTA_SWEEP.md all 30 cases and the box corners, with a margin, and the current limit
            PSCAD_TAC25.md    the TAC25 design (limit inside) in EMT, and the sign error it exposed
            MULTIBUS.md       step 1: the multi-bus design tool, and its EMT test on a three-bus network; network/ holds the runs
            FRAMES.md         the two-frame design (inverter frame, relay memory frame, limiter inside): the step-3 design point and its EMT checks
            STEP3_PILOT.md    step 3: the detectors on the EMT data with δ injected, the worst-case curve, structured instrument errors
            HIGHR.md          high fault resistance: where incremental 50N fails and the signal certifies detection, static and EMT
            IBR_GRID_SCREEN.md  an inverter-fed relay end: what still detects without δ
            aux_signal_toy_weak_sg.json  the designed δ the synthetic detectors read; kept in place
            review/, review_wp1/, review_synth/, adaptgrid/, cigremv/  re-run JSONs and generated tables
REVIEW.md   the technical review: findings, claim-by-claim verdict, roadmap
review/     WP1_REPORT.md   design-tool findings with commands and JSON keys
            SYNTH_REPORT.md synthetic-pipeline findings
            bridge/         five specialist reviews and the lead review of running the design
                            method on CIGRE MV
logs/       run logs and checkpoints of the long experiments (ckpt/, fig/)
data/       EMT archives, caches and PSCAD working copies, git-ignored: nothing in this repository
            ships data
papers/     README.md reading list with links, fetch.sh to download the open-access PDFs;
            notes/ reading notes
archive/    README.md the September result sections and completed status items, verbatim
            results/  superseded result documents, figures and JSON (RESULTS, DETECTION, ZONE,
                      REAL_DOUBLELINE, REAL_TESTGRID, REAL_ML), each replaced by a later re-run
docs/       PLAN.md   project plan, milestones, deliverables, target venues
            PSCAD.md  the simulation plan: license check, which model, what a run must produce
            STEP3.md  step 3 plan and main configuration: detectors, data, the two frames, the pilot's go/no-go
            I2_DIRECTION.md  the I2-suppressing-inverter direction study, pre-registered stage by stage, with results
            LONG_LINES.md    the longer-lines detection study, pre-registered, with results (done 31 Oct 2026)
            TEAM_BRIEF.md   onboarding note for the team (September; status header added 19 Oct)
            notes/    SORULAR_CEVAPLAR.md (the project's Q&A, Turkish), step3_for_taylor.md (write-up and draft email, deferred),
                      taylor_matrix_note.md (note to the author on the Fig. 3 matrix, not sent),
                      dorukhan_reading_work.md (relay reading notes, lessons 1–8 of 12)
```

## Reading order

All 46 papers in `papers/` have been read; notes are in `papers/notes/` (36 PDFs in git, 10 paywalled ones held locally in the git-ignored `papers/library/`).

1. Everyone: [`papers/notes/SYNTHESIS.md`](papers/notes/SYNTHESIS.md), then Taylor &
   Domínguez-García, *Auxiliary Signal-Based Distance Protection in Inverter-Dominated Power
   Systems* (arXiv 2311.10880). It is five pages and it is the clearest statement of the idea.
2. Then the Sandia gap analysis, the sections on what is missing.
3. Per role: see [papers/README.md](papers/README.md). For how a distance element is
   actually set in practice, and for the instrument-transformer limits our assumptions rest
   on, read §H of that file (six SEL papers) and
   [`papers/notes/E_practitioner_settings.md`](papers/notes/E_practitioner_settings.md).

## Open items

Completed items are listed in [archive/README.md](archive/README.md). What is open, in order:

1. ~~Fix the faulted-phase selector~~ **withdrawn**: the defect was an artefact of misaligned phasor windows
   in our analysis script, fixed on 16 Oct 2026; the selector was right all along (REVIEW.md §7 row 48).
2. ~~**PSCAD groundwork**~~ **done** (16–19 Oct): PSCAD is driven from Python on our own grids; the shipped
   examples were left after the first runs ([results/PSCAD_FIRST.md](results/PSCAD_FIRST.md)).
3. **How inverters work** (Prof. Taylor's request): studied by building the averaged grid-following model, with
   three negative-sequence modes, a settable limiter and a PLL-like reference ([results/PSCAD_INVERTER.md](results/PSCAD_INVERTER.md), [docs/STEP3.md](docs/STEP3.md) §"the two frames"); no written note yet, grid-forming not modelled.
4. ~~**IRTSD in PSCAD**~~ **not pursued**: the project went via our own two- and three-bus grids (Plan B in [docs/PSCAD.md](docs/PSCAD.md)).
5. ~~**The EMT study with δ injected**~~ **done** on the three-bus grid: step 3 (PRs #44, #56) and the I₂ study (PRs #57, #58). The Baeckeland 14-bus grid-forming model remains open (item 11).
6. An IBR-appropriate rung in the conventional baseline (offset quadrilateral, 32G / 32WI / TD32),
   before any inverter-dominated data.
7. ~~Multiple-model Kalman filter detector (Pirani et al. 2022) in the comparison.~~ **done** as D2 in step 3.
8. Report the pre-fault label leak and the resampling look-ahead to the EvEMTBench authors.
9. Embedded latency on a board (step 4 of the deck).
10. Conference paper (target: NAPS 2027).
11. **The deck's remaining scenarios:** longer lines ~~in progress~~ **done** 31 Oct 2026 ([docs/LONG_LINES.md](docs/LONG_LINES.md), rows 66–68: not supported up to 2× on the three-bus network); grid-forming
    not started (needs a grid-forming inverter model in PSCAD).
12. The write-up for Prof. Taylor ([docs/notes/step3_for_taylor.md](docs/notes/step3_for_taylor.md)): **deferred** on 18 Oct 2026
    (the team works on its own for now); kept current, not to be sent yet.
13. **Relay fundamentals first** (Prof. Taylor, 3 Nov 2026; multi-inverter and grid-forming work waits behind this):
    what a relay is, its types and settings, and a small circuit with a relay in PSCAD. In progress: the 51 relay
    circuit built by hand in PSCAD (PR #72, `pscad/relay/`); relay reading notes, lessons 1–8 of 12
    ([docs/notes/dorukhan_reading_work.md](docs/notes/dorukhan_reading_work.md)).

## License

Not yet chosen. Code is the team's; papers in `papers/` are linked, not redistributed.

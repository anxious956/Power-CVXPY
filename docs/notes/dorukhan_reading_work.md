# Dorukhan reading work: protective relaying

*17 Nov 2026, updated 1 Dec 2026*

At the 3 Nov meeting Prof. Taylor asked us to first understand what a relay is, its types and its settings, and to build a small, simple circuit with a relay in it.
The work is split two ways:
- **Asmar** built the first relay circuit in PSCAD: a 51 overcurrent relay on a 13.8 kV line ([PR #72](https://github.com/anxious956/Power-CVXPY/pull/72), `pscad/relay/r51_hand.pscx`, figures in `docs/figures/relay51/`).
- **Dorukhan** is working through a 12-lesson reading plan on protection.

This file records lessons 1–8 and lists what lessons 9–12 will cover.

| Lesson | Topic | Status |
|---|---|---|
| 1 | Power-system basics | Done |
| 2 | Faults | Done |
| 3 | The protection system and its philosophy | Done |
| 4 | Overcurrent (50/51) | Done |
| 5a | Symmetrical components: the three sequences | Covered; check questions open |
| 5b | Sequence networks: faults in sequence terms | Covered; check questions open |
| 6 | Directional relays (67/32) | Covered; check questions open |
| 7 | Distance relays (21) | Covered; check questions open |
| 8 | Differential (87) and communication-assisted schemes | Covered; check questions open |
| 9–12 | See "Still to cover" below | To do |

"Done" means the lesson's check questions were answered. "Covered" means the lesson was read but its check questions are still open.

---

## Part A: Foundations

### 1. Power-system basics

- **Phasors.** A 60 Hz sinusoid is written as a magnitude and an angle (for example 1∠−30°), so AC circuits can be solved with complex numbers.
- **Impedance** Z = R + jX. A transmission line is mostly series inductance, so it can be modelled as an R–L impedance that grows with length. This is why a distance relay can estimate how far away a fault is from Z = V/I.
- **Power** S = P + jQ. Reactive power Q sloshes back and forth between the source and the line's inductance and capacitance each cycle; it does no net work but loads the wires.
- **Per-unit.** Pick a base S and V, then:
  - I_base = S_base / (√3 · V_base)
  - Z_base = V_base² / S_base

  Example: 20 kV and 10 MVA give I_base = 288.7 A, so 1.2 pu is 346.4 A.
- **Stiff vs weak source.** A stiff source has a small source impedance and holds its voltage during a fault. A weak source (high source-to-line impedance ratio, SIR) does not, which makes relays struggle.

### 2. Faults

- A fault is an unintended path for current: a conductor touching ground, another phase, or both.
- **Types and how often they happen:**

  | Fault | Share of faults |
  |---|---|
  | Single line-to-ground (SLG) | 70–80% |
  | Line-to-line (LL) | 10–15% |
  | Double line-to-ground (LLG) | 5–10% |
  | Three-phase (3φ) | 2–5% |

  The three-phase fault is the rarest but usually gives the largest current (see 5b for the exception).
- **Fault resistance.**
  - Arc resistance (Warrington): R ≈ 28,700 · L / I^1.4, with L the arc length in metres and I in amps.
  - Tower-footing resistance is about 5–25 Ω.
  - A *bolted* fault has zero fault resistance.
- **Why fault current is large.** The fault bypasses the load, so only the small source and line impedances limit the current. For an SLG fault:

  I_f = 3E / (Z₁ + Z₂ + Z₀ + 3R_f)
- **Inverters are different.** Their controller caps the current at about 1.2 pu, so an inverter fault current is close to normal load current.
- **Per-phase drawings.** A single-phase circuit represents a balanced (three-phase) fault, and its bottom node is the neutral, not ground.

### 3. The protection system and its philosophy

- **The chain:**
  - The CT (5 A or 1 A secondary) and VT (about 120 V) scale the line's current and voltage down for the relay.
  - The relay decides within 1–2 cycles.
  - The breaker (device 52) opens in 2–3 cycles.
- **The DC trip circuit.** The relay contact closes a circuit made of the station battery, the relay contact, the 52a auxiliary contact and the trip coil. The 52a contact opens the circuit again once the breaker has opened.
  - It runs on a battery because the AC voltage collapses during a fault, which is exactly when the breaker has to open.
- **Zones of protection** overlap around every breaker.
  - The zone edge is set by the CT a relay is wired to. Each relay uses the CT on the far side of the breaker, so the breaker sits inside both zones.
  - If the zones only touched, a fault between the CTs would be in neither zone and would be cleared only by slow remote backup.
- **Primary and backup.**
  - Local backup: breaker-failure protection (50BF).
  - Remote backup: upstream relays, with a time delay.
- **Five design goals:** dependability (trips when it should), security (doesn't trip when it shouldn't), selectivity, speed and sensitivity.
  - Failing to trip violates dependability.
  - A false trip violates security. False trips can cascade: in the 2003 Northeast blackout, zone 3 relays tripped heavily loaded lines that had no fault.

## Part B: How relays decide

### 4. Overcurrent (50/51)

- **Device 50** (instantaneous) trips as soon as I exceeds its setting. **Device 51** (time overcurrent) waits longer the smaller the current is.
- **Pickup rule:** max load < pickup < min fault, with margin. If that window doesn't exist, overcurrent protection can't work.
- **IEEE very inverse curve (C37.112):** t = TD · (19.61 / (M² − 1) + 0.491), where M = I / I_pickup and TD is the time dial.
- **Coordination.**
  - The relay nearest the fault trips first, so only its section loses power. Everything downstream of whichever breaker opens goes dark.
  - Upstream relays wait a coordination time interval (CTI) of about 0.2–0.4 s.
  - Coordinate at the largest fault current both relays see.
- **Worked example.** Radial 13.8 kV feeder with relay R1 at bus A and R2 at bus B.
  - R2: pickup 400 A, TD 0.5 → 0.42 s at 3000 A.
  - R1: pickup 600 A, TD 0.6 → 0.79 s at 3000 A, a margin of 0.36 s.
  - R1's 50 element is set at 3750 A (1.25 × the bus B fault current).
  - Check calculation: R2 at 4000 A gives M = 10, so t = 0.345 s.
- **Cross-check against Asmar's PSCAD circuit (PR #72).** The relay there is the same curve: pickup 5 A secondary, TD 1, very inverse.
  - During the three-phase fault the relay current is 40.42 A, so M = 8.08 and t = 19.61 / 64.3 + 0.491 = 0.796 s.
  - PSCAD trips in 0.806 s.
- **Near inverters:**
  - Fault current is capped at 1.2 pu, about 600 A here, against about 500 A of normal load.
  - A 600 A pickup never trips.
  - A 300 A pickup trips on normal load after about 6.9 s.
  - There is no setting that gives both dependability and security.
- **Radial only.** With sources at both ends, fault current arrives from both sides, and the relay also needs to know direction (lesson 6).

### 5a. Symmetrical components: the three sequences

- **Fortescue (1918):** any three unbalanced phasors can be written as the sum of three balanced sets. The operator a = 1∠120° satisfies 1 + a + a² = 0.
- **The three sets:**
  - **Positive** (order A, B, C) is the normal grid.
  - **Negative** (order A, C, B) exists only when the system is unbalanced.
  - **Zero** has all three phases in phase. Its sum, 3I₀, must return through the neutral or ground.
- **Analysis (phase currents to sequences):**
  - I₀ = (Ia + Ib + Ic) / 3
  - I₁ = (Ia + a·Ib + a²·Ic) / 3
  - I₂ = (Ia + a²·Ib + a·Ic) / 3
- **Synthesis (sequences back to phase currents):**
  - Ia = I₀ + I₁ + I₂
  - Ib = I₀ + a²·I₁ + a·I₂
  - Ic = I₀ + a·I₁ + a²·I₂
- **Worked example.** A phase-A ground fault with Ia = 3, Ib = Ic = 0 gives I₀ = I₁ = I₂ = 1.
- **What each case looks like:**
  - A balanced load has only I₁.
  - A B-C fault has I₁ = −I₂ and I₀ = 0.
- **How a relay gets the numbers.**
  - 3I₀ is the residual current: Ia + Ib + Ic, taken from the common return of the three CTs.
  - Digital relays compute I₂ from the formula above.
  - Load is balanced, so 50N and 50Q can be set far more sensitively than phase overcurrent elements.
- **Project link.** A healthy grid has almost no negative sequence, so a negative-sequence injection δ from an inverter stands out. IEEE 2800 (2022) requires inverters to inject controlled negative-sequence current during unbalanced faults.

### 5b. Sequence networks: faults in sequence terms

- **Each sequence has its own per-phase network:**

  | Network | Source | Impedance |
  |---|---|---|
  | Positive | The generator EMF E | Z₁ |
  | Negative | None | Z₂ ≈ Z₁ for lines and transformers |
  | Zero | None | Z₀ ≈ 3·Z₁ for lines, plus 3·Z_n for neutral grounding |

  The zero network is referenced to ground. An ungrounded neutral or a delta winding opens it, so Z₀ = ∞ and I₀ = 0.
- **How the networks connect at the fault:**

  | Fault | Connection | I₁ |
  |---|---|---|
  | 3φ | Positive network only | E / Z₁ |
  | A-G | All three in series (I₀ = I₁ = I₂) | E / (Z₁+Z₂+Z₀+3R_f) |
  | B-C | Positive and negative in parallel (I₂ = −I₁, I₀ = 0) | E / (Z₁+Z₂+R_f) |
  | B-C-G | All three in parallel | E / (Z₁ + Z₂ ∥ (Z₀+3R_f)) |

  The fault resistance appears as 3R_f in the A-G case because it carries Ia = 3I₁ while each network carries only I₁.
- **Example** with X₁ = X₂ = 0.2 pu and X₀ = 0.6 pu:
  - 3φ: 5.0 pu
  - B-C: 4.33 pu (√3/2 of the three-phase current when Z₁ = Z₂)
  - A-G: 3.0 pu

  An A-G fault exceeds a three-phase fault only when X₀ < X₁, for example right next to a solidly grounded wye transformer.
- **What each element sees:**
  - 50N (3I₀) sees only ground faults.
  - 50Q (I₂) sees every unbalanced fault, but never a three-phase fault.
- **Negative-sequence voltage.** V₂ is largest at the fault and falls toward the source neutrals, because the negative network has no source except the fault. This is what 32Q direction uses.
- **Project link.** An inverter's Z₂ is set by its control, not by physics. An I₂-suppressing grid-following inverter is an open circuit in the negative network. IEEE 2800 requires I₂ that leads V₂ by about 90–100°, which makes it look inductive, roughly like a machine.

### 6. Directional relays (67/32)

- **Why direction.** In meshed grids, and with sources at more than one end, fault current reaches a fault from several sides.
  - Example: two parallel lines A–B with a fault on line 1 near B. The relays at the B end of each line carry the same current magnitude.
  - The relay on line 1 sees the fault forward and trips. The relay on line 2 sees it reverse and must block.
  - The A end of line 2 sees the fault forward but far, so knowing direction is not enough there: it also needs distance or time.
- **How.** Current has no direction on its own, so the relay measures the angle of I against a polarizing voltage.
  - For a forward fault, I lags V by about the line angle (60–85°).
  - For a reverse fault, I is shifted by 180°.
  - Classic rule: T = |V||I|cos(θ_I − θ_MTA), forward if T > 0, with the maximum torque angle (MTA) set to about the line angle.
- **67 = directional element + overcurrent element.** Load exporting also looks forward, so magnitude supervises the decision.
- **Close-in three-phase faults** collapse V, so the relay has no reference. Fixes:
  - Memory polarization: the relay holds the pre-fault V for a few cycles.
  - Cross (quadrature) polarization: use V_BC for phase A.
  - Sequence polarization.
- **Sequence directional elements.**
  - 67N / 32G compares 3I₀ with −3V₀.
  - 32Q uses V₂ / I₂, measured with I₂ positive into the line:
    - Forward fault: V₂/I₂ = −Z₂ of the network **behind** the relay, a negative impedance.
    - Reverse fault: a positive impedance.
- **Project link.** If the source behind the relay is an I₂-suppressing inverter, there is little or no I₂ for a forward fault, so 32Q cannot decide or misdirects. This is studied in Kasztenny 2022 (SEL) and in the repo's `docs/I2_DIRECTION.md`. Its finding:
  - Suppression breaks direction only as the inverter-interfaced share of the load behind the relay approaches 1.
  - IEEE 2800's V₂-referenced current restores direction.
  - A designed δ certifies direction for the set test but does not fix the conventional element.

### 7. Distance relays (21)

- **Principle.** For a bolted fault at a fraction m of the line, Z_seen = V/I = m·Z_L. The measured impedance is the distance to the fault, independent of source strength.
  - Load sits far away on the R-X plane: |Z| = V²/S, at a low angle.
  - The relay needs both a CT and a VT.
- **Zones:**

  | Zone | Reach | Delay | Job |
  |---|---|---|---|
  | 1 | 80–85% of the line | None | Fast primary protection |
  | 2 | ~120% of the line | ~0.3 s | Covers the last 15–20% |
  | 3 | Line + ~120% of the next line | ~1 s | Remote backup |

  Zone 1 underreaches on purpose: CT/VT errors, line-data errors and CVT transients would otherwise make it trip instantly for faults on the next line.
- **Characteristics on the R-X plane:**
  - **Mho:** a circle through the origin, so it is inherently directional, but it has limited resistive coverage.
  - **Quadrilateral:** separate reactive and resistive reaches, so it covers much more fault resistance. It is used for ground faults.
- **What distorts the measurement:**

  Z_seen = m·Z_L + R_f · (1 + I_other / I_relay)

  - Fault resistance is amplified by the current from the other end, and rotated if that current is out of phase. The relay then underreaches or overreaches.
  - Infeed at an intermediate bus makes zones 2 and 3 reach less far than their settings.
  - Heavy load at low voltage can enter zone 3 (load encroachment, the 2003 blackout mechanism).
- **Ground distance.** Z_AG = Va / (Ia + k₀·3I₀), with k₀ = (Z₀L − Z₁L) / (3Z₁L). A relay runs six loops: AG, BG, CG, AB, BC, CA.
- **Project link.** With a current-limited inverter on the relay side and a strong grid at the far end, I_other / I_relay can be about 5, at an angle set by the inverter's control.
  - Example: a fault at 50% of the line through 5 Ω looks like about 27 + j17 Ω, outside every zone.
  - Bolted faults still measure correctly.
  - The trouble comes from R_f, from the current angle, and from the sequence-based polarizing and directional elements.
  - Taylor & Domínguez-García model these unknowns as bounded sets, and choose a small negative-sequence auxiliary signal δ by convex optimization so that fault and normal operation are guaranteed to be separable.

### 8. Differential (87) and communication-assisted schemes

- **Differential principle (Kirchhoff's current law).** Count every current into the zone as positive; the zone is bounded by the CTs.
  - Healthy, or an external fault: I_A + I_B = 0.
  - Internal fault: I_A + I_B = the fault current.
  - The relay trips on I_op = |I_A + I_B|.
- **Percentage (biased) restraint.** CT saturation during big external faults creates false I_op, so the relay trips only above a slope.
  - Restraint current: I_rt = (|I_A| + |I_B|) / 2.
  - Typical dual slope: 30% at low current, 70% at high current.
  - Load never pushes the relay toward tripping, so the lesson 4 dilemma does not exist.
- **Selective and fast.** The zone ends exactly at the CTs, and the relay needs no reach setting, no coordination delay and no direction reference. It trips in 1–2 cycles.
- **Cost.**
  - Bus (87B), transformer (87T) and generator (87G) protection only needs wiring inside one substation.
  - Line differential (87L) needs a communication channel (usually fiber) and time alignment: 1 ms of misalignment is a 21.6° error at 60 Hz.
  - If the channel fails, 87L is blind, so distance elements stay on as a fallback.
- **Pilot schemes** send one bit instead of currents:

  | Scheme | Trips fast when | If the channel fails |
  |---|---|---|
  | DTT (direct transfer trip) | The trip bit arrives | No remote trip |
  | POTT (permissive overreaching transfer trip) | The local overreaching zone sees the fault forward and the other end's permission arrives | Secure: no fast trip |
  | DCB (directional comparison blocking) | The local zone sees the fault forward and no block signal arrives within ~1–2 cycles | Dependable: may overtrip |

  Both end-zone problems from lesson 7 are solved: a fault in the last 15% of the line is seen forward by both ends.
- **Project link.**
  - 87L is the most robust protection near inverters: it uses phase currents and KCL only. Even with both ends at 1.2 pu, an internal fault still trips.
  - Pilot schemes inherit the weaknesses of their distance and directional elements. A weak inverter end may never send permission; weak-infeed echo logic is a patch for this.
  - Distance protection, which the project builds on, decides from local measurements; 87L needs a channel to the other end.

---

## Still to cover

- **9. Instrument transformer limits.** CT saturation and CVT transients, and why the relay doesn't see the true current and voltage.
- **10. How inverters behave in a fault.** Synchronous generators vs inverters; current limiting; grid-following (inner and outer control loops, PLL) vs grid-forming; negative-sequence control; IEEE 2800.
- **11. Why relays fail near inverters, and Taylor's idea.** Which relays from lessons 4–8 break, and why; the auxiliary signal δ; the set-based (convex) design.
- **12. Read the repo with new eyes.** The README; Kasztenny 2022 (SEL); Taylor 2023; `papers/notes/E_practitioner_settings.md`; the meeting asks. Goal: explain the project in two minutes.

## Resources

- *Network Protection & Automation Guide* (GE / Alstom), free online: the chapters on fault calculation, CTs and VTs, overcurrent, distance and unit (differential) protection.
- Blackburn & Domin, *Protective Relaying: Principles and Applications*.
- Horowitz & Phadke, *Power System Relaying*.

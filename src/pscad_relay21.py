"""
Relay lesson 2: a distance relay (21), zone 1 mho, added to the lesson 1 circuit.

    source 13.8 kV - BRK - CT + VT - line 40 % (0.8 + j1.6) - [fault 40 %] - line 60 % (1.2 + j2.4) - BUS2 [fault, load]

    51 row (lesson 1):  Iabc -> phase A -> CT 200:5 -> FFT -> itoc51 -> TRIP51 -+
                                                                                OR -> latch -> BRK
    21 rows (new):      Vabc, Iabc -> FFT (3 phase SLD) -> 60 Hz magnitude + angle
                        -> l2l_imp: Z = (Va - Vb) / (Ia - Ib) -> R21, X21
                        -> mho_circle (zone 1, 80 % of the line) -> TRIP21 --------+

Primary ohms throughout (ideal CT and VT: kV / kA = ohm). Zone 1 reach 0.8 x 4.472 = 3.578 ohm at 63.4 deg;
the mho circle goes through the origin, centre 0.8 + j1.6, radius 1.789.
Reference copy for the hand build r21_hand. Run with PSCAD's own Python, PSCAD already started by the user:

    "C:/Program Files/Python37/python.exe" src/pscad_relay21.py <name> [key=value ...]
        floc=40 (fault at 40 % of the line) or floc=100 (at BUS2), rf=0.01 tfault=0.5 dur=1.5 run=1
        reach=0.8 (zone 1 reach, fraction of the line; reach=0 switches zone 1 off to see the settled impedance)
"""
import os, sys, glob, math

WORK = r"D:\JOSHUA_TAYLOR_data\data\pscad_work\relay"
VLL, F0 = 13.8, 60.0
XS = 0.5
RL, XL = 2.0, 4.0
SPLIT = 0.4                                   # the inner fault point, fraction of the line
PLOAD = 2.4
CT_PRIM, CT_SEC = 200.0, 5.0
REACH = 0.8                                   # zone 1, fraction of the line
W = 2 * math.pi * F0
Y1, Y2, Y3, Y4, Y5 = 13, 33, 46, 62, 80       # power, 51 relay, output channels, FFTs, 21 relay


def mho_setting(reach=REACH):
    """Centre (R, X) and radius of the zone 1 mho circle, primary ohms (reach 0: no circle, zone 1 off)."""
    zr = reach * complex(RL, XL)
    return zr.real / 2, zr.imag / 2, abs(zr) / 2


def build(pscad, name, floc=40, rf=0.01, tfault=0.5, dur=1.5, pickup=5.0, td=1.0, reach=REACH, notes=1):
    os.makedirs(WORK, exist_ok=True)
    if name in [p["name"] for p in pscad.projects()]:
        pscad.project(name).unload()
    for f in glob.glob(os.path.join(WORK, name + ".psc*")):
        os.remove(f)
    prj = pscad.create_case(os.path.join(WORK, name + ".pscx"))
    c = prj.canvas("Main")
    c.parameters(size="17X22", orient="LANDSCAPE")
    comp, wire = c.create_component, c.create_wire
    sig = lambda n, x, y: comp("master:datalabel", x, y, Name=n)
    note = lambda x, y, l1, l2=None: c.create_annotation(x, y, l1, l2)

    # ---- power circuit, single line, row Y1 ----
    comp("master:source_3", 6, Y1, Name="SRC", Type="4", Grnd="1", View="1", Spec="0", Vm=f"{VLL} [kV]",
         f=f"{F0} [Hz]", Tc="0.05 [s]", Ph="0.0 [deg]", L=f"{XS / W:.6g} [H]", L_=f"{XS / W:.6g} [H]")
    wire((8, Y1), (12, Y1))
    comp("master:breaker3", 14, Y1, NAME="BRK", View="1", ROFF="1.0e6 [ohm]", RON="0.005 [ohm]")
    wire((16, Y1), (21, Y1))
    comp("master:multimeter", 22, Y1, MeasI="1", CurI="Iabc", MeasV="1", VolI="Vabc", Name="CTVT")
    wire((23, Y1), (25, Y1))
    for x0, frac, tag in ((25, SPLIT, "40"), (35, 1 - SPLIT, "60")):
        comp("master:resistor", x0, Y1, R=f"{frac * RL:.6g} [ohm]", Name="R" + tag)
        wire((x0 + 2, Y1), (x0 + 4, Y1))
        comp("master:inductor", x0 + 4, Y1, L=f"{frac * XL / W:.6g} [H]", Name="L" + tag)
    wire((31, Y1), (35, Y1))                  # the 40 % point is x = 33
    wire((41, Y1), (52, Y1))                  # BUS2 is x = 44
    # one fault at each point; only the chosen one happens (the other is timed after the run)
    for xf, here in ((33, floc == 40), (44, floc == 100)):
        wire((xf, Y1), (xf, Y1 + 4))
        comp("master:tpflt", xf - 1, Y1 + 4, Name=f"FLT{xf}", Ctype="0", Grnd="1", View="1", RON=f"{rf} [ohm]",
             ROFF="1.0e6 [ohm]", A="1", B="1", C="1", G="1")
        wire((xf + 1, Y1 + 6), (xf + 2, Y1 + 6))
        comp("master:tfaultn", xf + 4, Y1 + 6, Name=f"T{xf}", TF=f"{tfault if here else 1000.0} [s]", DF="100 [s]")
    wire((52, Y1), (52, Y1 + 4))
    comp("master:resistive_load", 52, Y1 + 4, Name="LOAD", P=f"{PLOAD} [MW]", V=f"{VLL} [kV]", SD="0")

    # ---- 51 relay, row Y2 (as lesson 1), its trip now goes through an OR with the 21 trip ----
    sig("Iabc", 6, Y2 - 1)
    wire((6, Y2 - 1), (9, Y2 - 1))
    comp("master:datatap", 10, Y2, Index="1", Dim="1", Type="2")
    wire((10, Y2), (13, Y2))
    sig("Ia", 10, Y2)
    comp("master:gain", 15, Y2, G=f"{1000.0 * CT_SEC / CT_PRIM:.6g}", Name="CT_200_5")
    wire((17, Y2), (20, Y2))
    comp("master:fft", 24, Y2, Type="1", Size="0", F=f"{F0} [Hz]", AMod="0", PMod="1", Filt="1", Track="0")
    wire((28, Y2 - 2), (31, Y2 - 2))
    comp("master:datatap", 32, Y2 - 1, Index="1", Dim="1", Type="2")
    wire((32, Y2 - 1), (36, Y2 - 1))
    sig("Irelay", 34, Y2 - 1)
    comp("master:itoc51", 39, Y2 - 1, Name="R51", DF="1", RS="0", IPICK=f"{pickup}", TD=f"{td}", TYPS="0", CHS="2",
         intIP="IntIP", intOP="IntOP")
    wire((41, Y2 - 1), (47, Y2 - 1))          # to OR input 1 at (47, Y2 - 1)
    sig("TRIP51", 43, Y2 - 1)
    comp("master:logic_mult", 49, Y2, Type="1", Num_in="2", INTR="0")
    sig("TRIP21", 45, Y2 + 1)
    wire((45, Y2 + 1), (47, Y2 + 1))          # OR input 2
    wire((51, Y2), (53, Y2))
    comp("master:monostable", 55, Y2, Name="LATCH", T="100.0 [s]", INTR="0")
    wire((57, Y2), (60, Y2))
    sig("BRK", 60, Y2)

    # ---- 21 relay, measurement row Y4: FFT of Vabc and of Iabc, 60 Hz magnitude and angle of phases A, B ----
    for x0, q, src in ((14, "V", "Vabc"), (40, "I", "Iabc")):
        sig(src, x0 - 7, Y4)
        wire((x0 - 7, Y4), (x0 - 4, Y4))
        comp("master:fft", x0, Y4, Type="5", Size="0", F=f"{F0} [Hz]", AMod="0", PMod="0", Filt="1", Track="0")
        # magnitudes leave from the top (A at x0-2, B at x0): stair-step up, then right to a datatap
        for xp, rise, ph in ((x0 - 2, 8, "A"), (x0, 6, "B")):
            ytop = Y4 - rise
            wire((xp, Y4 - 4), (xp, ytop))
            wire((xp, ytop), (x0 + 1, ytop))
            comp("master:datatap", x0 + 2, ytop + 1, Index="1", Dim="1", Type="2")
            wire((x0 + 2, ytop + 1), (x0 + 6, ytop + 1))
            sig(f"{q}{ph}_m", x0 + 6, ytop + 1)
        # angles leave from the right (A at y-2, B at y)
        for yp, ph in ((Y4 - 2, "A"), (Y4, "B")):
            wire((x0 + 4, yp), (x0 + 6, yp))
            comp("master:datatap", x0 + 7, yp + 1, Index="1", Dim="1", Type="2")
            wire((x0 + 7, yp + 1), (x0 + 10, yp + 1))
            sig(f"{q}{ph}_p", x0 + 10, yp + 1)

    # ---- 21 relay, row Y5: impedance and the mho circle ----
    r0, x0r, rad = mho_setting(reach)
    comp("master:l2l_imp", 14, Y5, Name="ZAB", AngTyp="0", HoldT="0.1 [s]", RI="100.0 [ohm]", XI="0.0 [ohm]")
    for dy, n in ((-3, "VA_m"), (-2, "VA_p"), (-1, "IA_m"), (0, "IA_p"),
                  (1, "VB_m"), (2, "VB_p"), (3, "IB_m"), (4, "IB_p")):
        sig(n, 6, Y5 + dy)
        wire((6, Y5 + dy), (10, Y5 + dy))
    wire((19, Y5), (24, Y5))                  # R -> mho XX
    sig("R21", 22, Y5)
    wire((19, Y5 + 1), (21, Y5 + 1))
    wire((21, Y5 + 1), (21, Y5 + 2))
    wire((21, Y5 + 2), (24, Y5 + 2))          # X -> mho YY
    sig("X21", 23, Y5 + 2)
    comp("master:mho_circle", 27, Y5 + 1, Name="ZONE1", xy="0", x1=f"{r0:.4g}", y1=f"{x0r:.4g}", rd=f"{rad:.4g}")
    wire((30, Y5), (34, Y5))
    sig("TRIP21", 34, Y5)

    # ---- output channels ----
    pgb = {}
    chans = (("Ia", "kA", -3, 3), ("Irelay", "A", 0, 50), ("TRIP51", "", -0.1, 1.2), ("R21", "ohm", -1, 6),
             ("X21", "ohm", -1, 6), ("TRIP21", "", -0.1, 1.2), ("BRK", "", -0.1, 1.2))
    for k, (n, u, lo, hi) in enumerate(chans):
        x = 6 + 8 * k
        sig(n, x, Y3)
        wire((x, Y3), (x + 2, Y3))
        pgb[n] = comp("master:pgb", x + 2, Y3, Name=n, Units=u, UseSignalName="0", Min=str(lo), Max=str(hi))

    try:
        frame, g1, _ = c.create_graph(pgb["Ia"], 4, Y5 + 10)
        frame.set_parameters(title="Relay lesson 2: distance relay, zone 1 (mho)", markers=True, deltareadout=True,
                             xmarker=tfault, omarker=tfault + 0.03)
        g1.set_parameters(title="line current, phase A [kA]")
        g2, _ = frame.add_overlay_graph(pgb["R21"], pgb["X21"])
        g2.set_parameters(title="impedance the relay sees, R and X [ohm]")
        g3, _ = frame.add_overlay_graph(pgb["TRIP21"], pgb["TRIP51"], pgb["BRK"])
        g3.set_parameters(title="TRIP21, TRIP51, BRK (1 = trip / open)")
        frame.size = (50, 34)
    except Exception as e:
        print("graph not added:", type(e).__name__, e)

    # ---- labels ----
    for x, l1, l2 in ((7, "Source", "13.8 kV, X = 0.5 ohm"), (14, "Breaker", "BRK"), (22, "CT + VT", "Iabc, Vabc"),
                      (28, "Line 40 %", "0.8 + j1.6 ohm"), (38, "Line 60 %", "1.2 + j2.4 ohm"), (52, "Load", "2.4 MW")):
        note(x, Y1 - 5, l1, l2)
    note(32, Y1 + 11, "Fault at 40 %", f"{'ON at %g s' % tfault if floc == 40 else 'off'}")
    note(44, Y1 + 11, "Fault at BUS2", f"{'ON at %g s' % tfault if floc == 100 else 'off'}")
    for x, l1, l2 in ((8, "Phase A", "current [kA]"), (15, "Ideal CT", "200:5"), (24, "FFT", "60 Hz RMS"),
                      (38, "51 relay", "pickup 5 A, TD 1"), (49, "OR", "51 or 21"), (56, "Latch", "trip stays 1")):
        note(x, Y2 - 7, l1, l2)
    note(14, Y4 - 12, "FFT of Vabc", "60 Hz size [kV] and angle [rad]")
    note(40, Y4 - 12, "FFT of Iabc", "60 Hz size [kA] and angle [rad]")
    note(13, Y5 - 6, "Impedance (AB loop)", "Z = (Va - Vb) / (Ia - Ib)")
    note(29, Y5 - 6, f"Mho, zone 1 ({reach * 100:.0f} %)", f"centre {r0:.2g} + j{x0r:.2g}, radius {rad:.4g}")
    if notes:
        note(30, Y1 - 9, "Relay lesson 2: distance relay (21), zone 1 mho, on the lesson 1 feeder",
             "rows linked by name: Iabc, Vabc (CT/VT to relays), TRIP21 / TRIP51 (relays to OR), BRK (to breaker)")
    note(3, Y3 - 3, "Output channels", None)
    prj.parameters(time_duration=str(dur), time_step="50", sample_step="250", PlotType="OUT",
                   output_filename=name + ".out")
    prj.save()
    return prj


if __name__ == "__main__":
    import mhi.pscad
    name = sys.argv[1]
    kw = dict(a.split("=") for a in sys.argv[2:])
    run = int(kw.pop("run", 1))
    kw = {k: (int(v) if k in ("floc", "notes") else float(v)) for k, v in kw.items()}
    pscad = mhi.pscad.application()
    if not pscad.licensed():
        pscad.get_certificate(list(pscad.get_available_certificates().values())[0])
    prj = build(pscad, name, **kw)
    prj.build()
    for m in prj.messages():
        if m.status in ("error", "warning") or "float" in str(m.text).lower():
            print("  msg:", m.status, m.text)
    print("built", prj.name, kw)
    if run:
        prj.run()
        print("run done")

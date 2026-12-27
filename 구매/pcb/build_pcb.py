# -*- coding: utf-8 -*-
"""
Tyndall h4 point-source driver board (v2 - 2-layer bus routing).
4 independent channels (Red/Green/Blue/White), each: SPDT slide switch (used as
SPST on/off) -> fixed 220R resistor -> WH148-style pot (wired as rheostat,
wiper output) -> 2-pin output terminal. LEDs are OFF-BOARD, reached by long
2-core cable. Common BATT_POS and GND are routed as back-copper (B.Cu) bus
tracks with vias, so they never cross the front-copper (F.Cu) per-channel
signal tracks.
"""
import pcbnew

FP_BASE = "C:/Program Files/KiCad/10.0/share/kicad/footprints"

RESISTOR_LIB = FP_BASE + "/Resistor_THT.pretty"
RESISTOR_FP = "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"

TERM_LIB = FP_BASE + "/TerminalBlock_Phoenix.pretty"
TERM_FP = "TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal"

POT_LIB = FP_BASE + "/Potentiometer_THT.pretty"
POT_FP = "Potentiometer_Alps_RK09K_Single_Horizontal"

SW_LIB = FP_BASE + "/Button_Switch_THT.pretty"
SW_FP = "SW_Slide_SPDT_Straight_CK_OS102011MS2Q"

MM = pcbnew.FromMM


def mkpt(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def load(lib, name, ref, value, pos_mm, rot_deg=0):
    fp = pcbnew.FootprintLoad(lib, name)
    if fp is None:
        raise RuntimeError(f"footprint not found: {lib} / {name}")
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(mkpt(*pos_mm))
    if rot_deg:
        fp.SetOrientationDegrees(rot_deg)
    board.Add(fp)
    return fp


def get_or_make_net(name):
    net = board.FindNet(name)
    if net is not None:
        return net
    net = pcbnew.NETINFO_ITEM(board, name)
    board.Add(net)
    return net


def pad(fp, number):
    for p in fp.Pads():
        if p.GetNumber() == str(number):
            return p
    raise RuntimeError(f"pad {number} not found on {fp.GetReference()}")


def track(p1, p2, net, layer=pcbnew.F_Cu, width_mm=0.4):
    """Straight or L-shaped (horizontal-then-vertical) track between two points."""
    if p1.y == p2.y or p1.x == p2.x:
        pts = [p1, p2]
    else:
        mid = pcbnew.VECTOR2I(p2.x, p1.y)
        pts = [p1, mid, p2]
    for a, b in zip(pts, pts[1:]):
        if a == b:
            continue
        seg = pcbnew.PCB_TRACK(board)
        seg.SetStart(a)
        seg.SetEnd(b)
        seg.SetWidth(MM(width_mm))
        seg.SetLayer(layer)
        seg.SetNet(net)
        board.Add(seg)


def add_via(pos, net, drill_mm=0.6, diam_mm=1.0):
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(pos)
    via.SetDrill(MM(drill_mm))
    via.SetWidth(MM(diam_mm))
    via.SetNet(net)
    board.Add(via)
    return via


def detour_track(p1, p2, net, layer, offset_y_mm, width_mm=0.4):
    """U-shaped detour: drop by offset_y_mm, go horizontal, rise back to p2.y.
    Used to route around a component's OWN other pads that sit collinear
    between p1 and p2 (e.g. a 3-pin switch's other two pins)."""
    off = pcbnew.VECTOR2I(0, MM(offset_y_mm))
    a = p1
    b = pcbnew.VECTOR2I(p1.x, p1.y + off.y)
    c = pcbnew.VECTOR2I(p2.x, p1.y + off.y)
    d = p2
    for start, end in ((a, b), (b, c), (c, d)):
        if start == end:
            continue
        seg = pcbnew.PCB_TRACK(board)
        seg.SetStart(start)
        seg.SetEnd(end)
        seg.SetWidth(MM(width_mm))
        seg.SetLayer(layer)
        seg.SetNet(net)
        board.Add(seg)


board = pcbnew.BOARD()

W, H, MARGIN = 100.0, 100.0, 5.0
corners = [(MARGIN, MARGIN), (W - MARGIN, MARGIN), (W - MARGIN, H - MARGIN), (MARGIN, H - MARGIN)]
for i in range(4):
    seg = pcbnew.PCB_SHAPE(board)
    seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetStart(mkpt(*corners[i]))
    seg.SetEnd(mkpt(*corners[(i + 1) % 4]))
    seg.SetLayer(pcbnew.Edge_Cuts)
    seg.SetWidth(MM(0.15))
    board.Add(seg)

NET_BATT_POS = get_or_make_net("BATT_POS_6V")
NET_GND = get_or_make_net("GND_RETURN")

j_batt = load(TERM_LIB, TERM_FP, "J1", "BATT_IN_6V", (15, 13))

CHANNELS = [("RED", 25), ("GRN", 44), ("BLU", 63), ("WHT", 82)]

channel_fps = []
for name, y in CHANNELS:
    sw = load(SW_LIB, SW_FP, f"SW_{name}", f"SPDT_{name}", (18, y))
    r = load(RESISTOR_LIB, RESISTOR_FP, f"R_{name}", "220R", (34, y))
    pot = load(POT_LIB, POT_FP, f"RV_{name}", "WH148_1K", (62, y))
    jout = load(TERM_LIB, TERM_FP, f"J_{name}", f"LED_{name}_OUT", (85, y))
    channel_fps.append((name, sw, r, pot, jout))

pad(j_batt, 1).SetNet(NET_BATT_POS)
pad(j_batt, 2).SetNet(NET_GND)

batt_pos_via_pts = [pad(j_batt, 1).GetPosition()]
gnd_via_pts = [pad(j_batt, 2).GetPosition()]

for name, sw, r, pot, jout in channel_fps:
    net_ch_mid = get_or_make_net(f"{name}_SW_R")
    net_ch_wiper = get_or_make_net(f"{name}_WIPER")
    net_ch_out = get_or_make_net(f"{name}_LED_POS")

    pad(sw, 2).SetNet(NET_BATT_POS)   # common
    pad(sw, 1).SetNet(net_ch_mid)     # throw A (used as SPST NO contact)
    # pad 3 left unconnected (other throw)

    pad(r, 1).SetNet(net_ch_mid)
    pad(r, 2).SetNet(net_ch_wiper)
    pad(pot, 1).SetNet(net_ch_wiper)
    pad(pot, 2).SetNet(net_ch_out)    # wiper -> adjustable output
    # pot pad 3 left floating -> rheostat wiring

    pad(jout, 1).SetNet(net_ch_out)
    pad(jout, 2).SetNet(NET_GND)

    # local F.Cu signal chain, entirely within this row.
    # sw pad1 -> resistor: detour BELOW the row so this track doesn't cut
    # through the switch's own pad2 (common) / pad3 (unused), which sit
    # collinear between pad1 and the resistor.
    detour_track(pad(sw, 1).GetPosition(), pad(r, 1).GetPosition(), net_ch_mid, pcbnew.F_Cu, offset_y_mm=4.0)
    track(pad(r, 2).GetPosition(), pad(pot, 1).GetPosition(), net_ch_wiper, pcbnew.F_Cu)
    track(pad(pot, 2).GetPosition(), pad(jout, 1).GetPosition(), net_ch_out, pcbnew.F_Cu)

    batt_pos_via_pts.append(pad(sw, 2).GetPosition())
    gnd_via_pts.append(pad(jout, 2).GetPosition())

# ---- BATT_POS and GND as back-copper (B.Cu) bus. THT pads already bridge
#      F.Cu/B.Cu on their own, so tracks terminate directly at pad positions
#      with no separate via needed. ----

# BATT_POS bus: straight vertical-ish B.Cu run down the left side (switch
# column). The first hop (battery pad1 -> first switch) must detour below
# y=15 so it doesn't pass through the battery's own pad2 (GND), which sits
# a few mm to the right at the same y.
batt_pos_via_pts_sorted = sorted(batt_pos_via_pts, key=lambda p: p.y)
detour_track(batt_pos_via_pts_sorted[0], batt_pos_via_pts_sorted[1], NET_BATT_POS, pcbnew.B_Cu, offset_y_mm=3.0, width_mm=0.6)
for a, b in zip(batt_pos_via_pts_sorted[1:], batt_pos_via_pts_sorted[2:]):
    track(a, b, NET_BATT_POS, pcbnew.B_Cu, width_mm=0.6)

# GND bus: straight vertical-ish B.Cu run down the right side (output column).
gnd_via_pts_sorted = sorted(gnd_via_pts[1:], key=lambda p: p.y)  # exclude batt pad for now
for a, b in zip(gnd_via_pts_sorted, gnd_via_pts_sorted[1:]):
    track(a, b, NET_GND, pcbnew.B_Cu, width_mm=0.6)

# Connect battery GND pad to that bus via a detour along y=8 (above the
# component rows entirely), so it never runs alongside/through the
# BATT_POS vertical bus that occupies x~22, y 15-110.
batt_gnd_pt = gnd_via_pts[0]
first_bus_pt = gnd_via_pts_sorted[0]
via_top = pcbnew.VECTOR2I(batt_gnd_pt.x, MM(8))
track(batt_gnd_pt, via_top, NET_GND, pcbnew.B_Cu, width_mm=0.6)
top_at_bus_x = pcbnew.VECTOR2I(first_bus_pt.x, MM(8))
track(via_top, top_at_bus_x, NET_GND, pcbnew.B_Cu, width_mm=0.6)
track(top_at_bus_x, first_bus_pt, NET_GND, pcbnew.B_Cu, width_mm=0.6)

out_path = "tyndall_h4_led_driver.kicad_pcb"
board.Save(out_path)
print("saved", out_path)
print("footprints:", len(board.GetFootprints()))
print("tracks:", len(list(board.GetTracks())))

# -*- coding: utf-8 -*-
"""Them 3 mat bang Tram 500kV (OPY) vao Nha may Ialy, theo so do cua QD ban hanh 27/11/2026.
  python tools/them_tram500.py "<PDF QD>" <file custom xuat ra>
Trang 2: san phan phoi (SPP); trang 3: EL.550; trang 4: EL.546.
Toa do ben duoi doc theo anh 170 dpi cua trang PDF; 1 don vi ban ve = 0,1 m.
  nha van hanh: 40 px/m (cua don 38 px = 0,95 m) ; san phan phoi: suy ra tu be rong nha van hanh (243 px = 34,35 m).
Ghi thang plant.json / exit.json / floors/*.png; vat tu ve (tuong, cua, hong nuoc...) ghi ra file rieng de nap len Supabase."""
import json, sys, os
import pymupdf
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'data', 'ialy')
DPI = 170
SPP, T550, T546 = 32, 33, 34
KHUNG = {   # px: khung cat anh, tam toa do, ti le (don vi / px)
    SPP:  {'trang': 2, 'cat': (395, 100, 1565, 1130), 'tam': (980, 615), 'k': 10 / 7.0742,
           'ten': 'Trạm 500kV — sân phân phối (OPY)', 'cao': 530.0},   # so do khong ghi cao trinh -> ten khong mang so
    T550: {'trang': 3, 'cat': (200, 245, 1725, 975), 'tam': (962, 605), 'k': .25,
           'ten': 'EL. 550 — nhà vận hành Trạm 500kV', 'cao': 550.0},
    T546: {'trang': 4, 'cat': (200, 245, 1725, 975), 'tam': (962, 605), 'k': .25,
           'ten': 'EL. 546 — nhà vận hành Trạm 500kV', 'cao': 546.0},
}
def uv(t, x, y): q = KHUNG[t]; return round((x - q['tam'][0]) * q['k'], 2), round((y - q['tam'][1]) * q['k'], 2)
V = {SPP: [], T550: [], T546: []}
def them(tg, lo_,  x0, y0, x1, y1, ten, **kw):
    n = sum(o['type'] == lo_ for o in V[tg]) + 1
    a, b = uv(tg, x0, y0), uv(tg, x1, y1)
    o = {'type': lo_, 'id': 'T5%s%d_%d' % (lo_[:3], tg, n), 'u0': a[0], 'v0': a[1], 'u1': b[0], 'v1': b[1], 'h': 0, 'base': 0, 'name': ten if '%d' not in ten else ten % n}
    o.update(kw); V[tg].append(o)
def tuong(t, *P, day=.25):
    for a, b in zip(P, P[1:]): them(t, 'wall', *a, *b, 'Tường %d', h=3.6, t=day)
def cua(t, H, E, tip, kind='don'):       # tip: phia canh mo ra
    d = (E[0] - H[0], E[1] - H[1]); r = (tip[0] - H[0], tip[1] - H[1])
    them(t, 'door', *H, *E, 'Cửa %d', h=2.1, kind=kind, flip=d[0] * r[1] - d[1] * r[0] < 0)
def hang(t, y, xs, doi=(), don=()):      # tuong ngang bi cua cat: xs = (dau, cuoi)
    x = xs[0]
    for a, b in sorted([(c[0], c[1]) for c in doi] + [(min(c[:2]), max(c[:2])) for c in don]):
        tuong(t, (x, y), (a, y)); x = b
    tuong(t, (x, y), (xs[1], y))
    for a, b, d in doi: cua(t, (a, y), (b, y), (a, y + 40 * d), 'doi')
    for h, e, d in don: cua(t, (h, y), (e, y), (h, y + 40 * d))
def wc(t):
    tuong(t, (1547, 717), (1547, 905), day=.12); tuong(t, (1503, 789), (1591, 789), day=.12)
    tuong(t, (1497, 835), (1597, 835), day=.12); tuong(t, (1449, 835), (1458, 835), day=.12); tuong(t, (1636, 835), (1644, 835), day=.12)
    cua(t, (1458, 835), (1497, 835), (1458, 875)); cua(t, (1636, 835), (1597, 835), (1636, 875))
L, R, T, C1, C2, B = 280, 1644, 298, 612, 717, 912

# ---------------- EL.550
t = T550
hang(t, T, (L, R), doi=[(536, 608, -1), (1121, 1193, -1), (1510, 1583, -1)])
hang(t, C1, (L, R), doi=[(536, 608, -1), (780, 852, -1), (1167, 1239, -1), (1281, 1353, -1)])
hang(t, C2, (L, 670), doi=[(536, 608, -1)])
hang(t, C2, (865, R), doi=[(1100, 1214, 1)], don=[(1461, 1500, 1), (1632, 1593, 1)])
hang(t, B, (L, R))
tuong(t, (L, T), (L, B)); tuong(t, (R, T), (R, 629)); tuong(t, (R, 701), (R, B)); cua(t, (R, 629), (R, 701), (R + 40, 629), 'doi')
for x in (670, 1254): tuong(t, (x, T), (x, 479)); tuong(t, (x, 579), (x, C1))
for x in (670, 865, 1449): tuong(t, (x, C2), (x, B))
wc(t)
# ---------------- EL.546
t = T546
hang(t, T, (L, R))
hang(t, C1, (L, R), doi=[(687, 759, 1), (970, 1042, 1)], don=[(297, 335, -1), (653, 614, -1), (1076, 1115, -1)])
hang(t, C2, (L, 670), don=[(292, 330, 1), (658, 619, 1)])
hang(t, C2, (1059, R), doi=[(1072, 1144, -1), (1364, 1437, -1)], don=[(1461, 1500, 1), (1632, 1593, 1)])
hang(t, B, (L, 865)); hang(t, B, (1059, R))
hang(t, 837, (865, 1059), doi=[(903, 1020, 1)])
tuong(t, (L, T), (L, 629)); tuong(t, (L, 701), (L, B)); cua(t, (L, 629), (L, 701), (L - 40, 629), 'doi')
tuong(t, (R, T), (R, 320)); cua(t, (R, 320), (R, 358), (R + 40, 320)); tuong(t, (R, 358), (R, 555)); cua(t, (R, 594), (R, 555), (R + 40, 594))
tuong(t, (R, 594), (R, 629)); cua(t, (R, 629), (R, 701), (R + 40, 629), 'doi'); tuong(t, (R, 701), (R, B))
for x in (475, 670, 1059, 1254): tuong(t, (x, T), (x, C1))
for x in (475, 670, 865, 1059, 1449): tuong(t, (x, C2), (x, B))
wc(t)
them(t, 'thangbo', 767, 745, 767, 860, 'Cầu thang trong nhà EL.546 → EL.550', h=4, w=1.5)

# ---------------- thiet bi tren so do (vi tri tam ky hieu)
BINH = {   # (loai, so): (x, y)
    T546: [('ABC8', 1, 347, 700), ('CO2', 1, 375, 700), ('CO2', 2, 434, 638), ('ABC8', 2, 462, 638), ('CO2', 3, 927, 638), ('ABC8', 3, 955, 638),
           ('ABC8', 4, 1322, 700), ('CO2', 4, 1349, 700), ('CO2', 5, 1461, 631), ('ABC8', 5, 1489, 631)],
    T550: [('CO2', 6, 1461, 631), ('ABC8', 6, 1489, 631), ('CO2', 7, 1014, 744), ('ABC8', 7, 1042, 744), ('ABC8', 8, 1127, 595), ('CO2', 8, 1154, 595),
           ('ABC8', 9, 737, 595), ('CO2', 9, 764, 595), ('CO2', 10, 652, 318), ('CO2', 11, 652, 345), ('CO2', 13, 494, 595), ('CO2', 14, 522, 595),
           ('CO2', 15, 434, 638), ('ABC8', 10, 462, 638)],
}
NUT = {T546: [(360, 640), (1509, 633), (885, 748)], T550: [(338, 640), (627, 700), (1511, 635)]}
EXIT = {T546: [(657, 637), (1005, 601), (964, 825), (292, 665), (1633, 663)], T550: [(813, 637), (1629, 663)]}
DEN = {T546: [(290, 458), (658, 459), (680, 459), (1050, 458), (1070, 458), (1479, 308), (1479, 602), (460, 827), (488, 827), (714, 902), (1259, 730), (1259, 899)],
       T550: [(444, 308), (818, 308), (1029, 308), (1422, 308), (660, 454), (680, 454), (1244, 454), (358, 602), (1422, 602), (444, 727), (972, 727), (1304, 727), (875, 827), (1439, 827), (444, 902)]}
HONG = {T546: [('15', 494, 624), ('15', 1427, 624)], T550: [('16', 494, 624), ('17', 1428, 624)],
        SPP: [('01', 1515, 245), ('02', 1252, 222), ('03', 967, 222), ('04', 699, 222), ('05', 470, 264), ('06', 422, 558), ('07', 422, 922), ('08', 622, 1106),
              ('09', 873, 1106), ('10', 1102, 1106), ('11', 1353, 1106), ('12', 1537, 879), ('13', 1537, 558), ('18', 1275, 147)]}
for t, l in HONG.items():
    for so, x, y in l: them(t, 'hong', x, y, x, y, 'Họng nước HCC-T500.' + so, ma='HCC-T500.' + so, ky='HCC-T500.' + so, **({'ngoai': True} if t == SPP else {}))
for t, l in DEN.items():
    for x, y in l: them(t, 'emg', x, y, x, y, 'Đèn chiếu sáng sự cố %d', h=2.6)
# ---------------- san phan phoi: hang rao, cong, nha van hanh, dan cot (chieu cao dan cot chi de minh hoa)
t = SPP
def rao(*P):
    for a, b in zip(P, P[1:]): them(t, 'rail', *a, *b, 'Hàng rào %d', h=2)
rao((1230, 209), (1427, 209)); rao((1472, 209), (1500, 209), (1551, 260), (1551, 1120), (408, 1120), (408, 296), (512, 209), (744, 209)); rao((785, 209), (984, 209))
them(t, 'box', 984, 118, 1227, 183, 'Nhà vận hành', h=8)
CAO = 16
def cot(x, y): them(t, 'box', x - 3.5, y - 3.5, x + 3.5, y + 3.5, 'Cột dàn %d', h=CAO)
def dan(a, b):
    r = 3
    them(t, 'box', a[0] - (r if a[0] == b[0] else 0), a[1] - (r if a[1] == b[1] else 0), b[0] + (r if a[0] == b[0] else 0), b[1] + (r if a[1] == b[1] else 0), 'Xà dàn %d', h=1, base=CAO)
D = [((641, 286), (641, 484)), ((1077, 286), (1077, 484)), ((1510, 286), (1510, 484)), ((880, 286), (1275, 286)), ((457, 593), (613, 593)), ((1106, 593), (1262, 593)),
     ((457, 1015), (613, 1015)), ((1106, 1015), (1262, 1015)), ((860, 593), (860, 1015)), ((1391, 593), (1391, 1015)), ((914, 804), (1010, 804))]
C = dict.fromkeys([p for d in D for p in d] + [(860, 804), (1391, 804)])
for p in C: cot(*p)
for a, b in D: dan(a, b)

if __name__ == '__main__':
    pdf = pymupdf.open(sys.argv[1]); s = 72 / DPI
    P = json.load(open(os.path.join(G, 'plant.json'), encoding='utf-8')); E = json.load(open(os.path.join(G, 'exit.json'), encoding='utf-8'))
    P['floors'] = [f for f in P['floors'] if f['page'] not in KHUNG]; P['items'] = [i for i in P['items'] if i['floor'] not in KHUNG]
    E['items'] = [i for i in E['items'] if i['floor'] not in KHUNG]
    for t, q in KHUNG.items():
        x0, y0, x1, y1 = q['cat']
        pdf[q['trang'] - 1].get_pixmap(clip=pymupdf.Rect(x0 * s, y0 * s, x1 * s, y1 * s), dpi=150).save(os.path.join(G, 'floors', 'tram500_%d.png' % t))
        b = [*uv(t, x0, y0), *uv(t, x1, y1)]
        P['floors'].append({'page': t, 'name': q['ten'], 'elevation': q['cao'], 'note': '', 'image': 'tram500_%d.png' % t, 'georef': 'unit-axis', 'scale': 1.0,
                            'box': b, 'footprint': b, 'walls': [], 'doors': [], 'cabinets': [], **({'ngoaiTroi': True} if t == SPP else {})})
        for loai, so, x, y in BINH.get(t, []):
            u, v = uv(t, x, y); v2, m = ('BỘT', 'B') if loai == 'ABC8' else ('CO2', 'CO2-')
            P['items'].append({'id': 'IA-T500-%s%02d' % (m.strip('-'), so), 'floor': t, 'type': loai, 'bx': u, 'by': v, 'room': None, 'ma': '%s%02d' % (m, so), 'ky': '%s-T500kV-%03d-PX1' % (v2, so)})
        for n, (x, y) in enumerate(NUT.get(t, []), 1):
            u, v = uv(t, x, y); P['items'].append({'id': 'IA-T500-NA%d-%d' % (t, n), 'floor': t, 'type': 'NUTBAO', 'bx': u, 'by': v, 'room': None})
        for n, (x, y) in enumerate(EXIT.get(t, []), 1):
            u, v = uv(t, x, y); E['items'].append({'id': 'IAEX-%d-%02d' % (t, n), 'floor': t, 'bx': u, 'by': v, 'dir': 'ngang'})
    for ten, j in (('plant.json', P), ('exit.json', E)): json.dump(j, open(os.path.join(G, ten), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(V, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
    print({t: {k: sum(o['type'] == k for o in l) for k in dict.fromkeys(o['type'] for o in l)} for t, l in V.items()}, 'binh', sum(map(len, BINH.values())))

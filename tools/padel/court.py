"""E2A Padel Studio: court geometry (FIP Rules of Padel: 20 x 10 m, net 0.88 m centre / 0.92 m posts, service lines 6.95 m from the net).

Play space (metres): x across the court (-5 .. 5), y along it from the near back wall (0) to the far back wall (20), z up. Net at y = 10.
Enclosure (common FIP-compliant build, verify against the venue): back walls glass 3 m + 1 m mesh; side walls glass in the first 4 m from each
back wall (0-2 m: 3 m high, 2-4 m: 2 m glass + 1 m mesh), mesh 3 m high in the middle 12 m. A served ball that touches mesh before its second
bounce is a fault; glass is in play.
"""
L, W = 20.0, 10.0
NET_Y = 10.0
SERVICE = 6.95                     # from the net
SL_NEAR, SL_FAR = NET_Y - SERVICE, NET_Y + SERVICE   # 3.05, 16.95
BALL_R = 0.0325
NET_H_C, NET_H_P = 0.88, 0.92


def net_h(x):
    return NET_H_C + (NET_H_P - NET_H_C) * (abs(x) / (W / 2)) ** 2


def side_wall(y, z):
    """material of the side wall at distance y along the court and height z: 'glass', 'mesh' or None (open, above the enclosure)"""
    d = min(y, L - y)
    if d <= 2.0:
        return 'glass' if z <= 3.0 else ('mesh' if z <= 4.0 else None)
    if d <= 4.0:
        return 'glass' if z <= 2.0 else ('mesh' if z <= 3.0 else None)
    return 'mesh' if z <= 3.0 else None


def back_wall(z):
    return 'glass' if z <= 3.0 else ('mesh' if z <= 4.0 else None)


def service_box(side, half):
    """service box of the receiving side: half='near'|'far', side +1 (x>0) or -1 (x<0) -> (x0, x1, y0, y1)"""
    x0, x1 = (0.0, W / 2) if side > 0 else (-W / 2, 0.0)
    return (x0, x1, SL_NEAR, NET_Y) if half == 'near' else (x0, x1, NET_Y, SL_FAR)

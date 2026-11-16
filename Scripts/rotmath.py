# -*- coding: utf-8 -*-
"""Математика Rotator (как в UE) для компенсации pivot моделей.
FRotator::Quaternion: SP,CP,SY,CY,SR,CR — полууглы; quat=(SR*CP*CY - CR*SP*SY,
CR*SP*CY + SR*CP*SY, CR*CP*SY - SR*SP*CY, CR*CP*CY + SR*SP*SY).
Проверено: воспроизводит kit_calibration.json (v = R(c_local)).
"""
import math

def rotator_to_matrix(pitch, yaw, roll):
    """Возвращает 3x3 матрицу (список строк) для rotator в градусах.
    Знак pitch инвертирован относительно правого базиса — так совпадает с UE
    (проверено по kit_calibration.json)."""
    h = math.pi / 360.0
    pitch = -pitch
    sp, cp = math.sin(pitch * h), math.cos(pitch * h)
    sy, cy = math.sin(yaw * h), math.cos(yaw * h)
    sr, cr = math.sin(roll * h), math.cos(roll * h)
    x = sr * cp * cy - cr * sp * sy
    y = cr * sp * cy + sr * cp * sy
    z = cr * cp * sy - sr * sp * cy
    w = cr * cp * cy + sr * sp * sy
    n = math.sqrt(x*x + y*y + z*z + w*w)
    x, y, z, w = x/n, y/n, z/n, w/n
    # матрица из кватерниона (row-major, вектор-столбец)
    R = [
        [1-2*(y*y+z*z), 2*(x*y-z*w),   2*(x*z+y*w)],
        [2*(x*y+z*w),   1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w),   2*(y*z+x*w),   1-2*(x*x+y*y)],
    ]
    return R

def apply_rot(R, v):
    return [sum(R[i][j]*v[j] for j in range(3)) for i in range(3)]

if __name__ == "__main__":
    import json, os
    os.chdir(r"E:\Games-with-AI\Renova 5.8")
    cal = json.load(open('Scripts/kit_calibration.json', encoding='utf-8'))
    rots = {"X": (90, 0, 0), "Y": (90, 90, 0), "Z": (0, 0, 0)}
    ok = True
    for mesh, rots_d in cal.items():
        if "Z" not in rots_d:
            print(f"{mesh:10s} (нет Z — c_local берём из get_bounds)")
            continue
        c = rots_d["Z"]["v"]  # c_local (identity)
        for rname, v_meas in rots_d.items():
            p, yw, rl = rots[rname]
            R = rotator_to_matrix(p, yw, rl)
            v_pred = apply_rot(R, c)
            v_meas = v_meas["v"] if isinstance(v_meas, dict) else v_meas
            err = max(abs(v_pred[i]-v_meas[i]) for i in range(3))
            status = "OK" if err < 1.0 else "MISMATCH"
            if err >= 1.0:
                ok = False
            print(f"{mesh:10s} {rname}: предсказ {['%.1f'%x for x in v_pred]} измер {v_meas} {status}")
    print("ВСЕ ОК" if ok else "ЕСТЬ РАСХОЖДЕНИЯ")

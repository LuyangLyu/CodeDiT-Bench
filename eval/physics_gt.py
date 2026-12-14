"""Analytic / numeric ground truth for CodeDiT-Bench physics tasks (no external deps beyond numpy)."""
import math
import numpy as np


def incline(theta_deg, mu, g, length_m, dt=1 / 240):
    th = math.radians(theta_deg)
    a = g * (math.sin(th) - mu * math.cos(th))
    t_end = math.sqrt(2 * length_m / a) if a > 0 else 0.0
    t = np.arange(0, t_end + dt, dt)
    s = 0.5 * a * t ** 2
    return {"t": t, "s": s, "a": a, "t_end": t_end}


def projectile(v0, angle_deg, g, h0=0.0, dt=1 / 240):
    th = math.radians(angle_deg)
    vx, vy = v0 * math.cos(th), v0 * math.sin(th)
    t_end = (vy + math.sqrt(vy ** 2 + 2 * g * h0)) / g
    t = np.arange(0, t_end + dt, dt)
    x, y = vx * t, h0 + vy * t - 0.5 * g * t ** 2
    return {"t": t, "x": x, "y": y, "apex": h0 + vy ** 2 / (2 * g), "range": vx * t_end, "t_end": t_end}


def pendulum(length_m, theta0_deg, g, t_end=8.0, dt=1 / 480):
    """Numerical (RK4) nonlinear pendulum; returns exact period estimated from zero crossings."""
    th, om = math.radians(theta0_deg), 0.0

    def f(th, om):
        return om, -g / length_m * math.sin(th)

    ts, ths = [0.0], [th]
    t = 0.0
    while t < t_end:
        k1 = f(th, om)
        k2 = f(th + 0.5 * dt * k1[0], om + 0.5 * dt * k1[1])
        k3 = f(th + 0.5 * dt * k2[0], om + 0.5 * dt * k2[1])
        k4 = f(th + dt * k3[0], om + dt * k3[1])
        th += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        om += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        t += dt
        ts.append(t)
        ths.append(th)
    ts, ths = np.array(ts), np.array(ths)
    return {"t": ts, "theta": ths, "period": estimate_period(ts, ths)}


def elastic_collision_1d(m1, m2, v1, v2, x1, x2, radius, t_end=4.0, dt=1 / 240):
    t = np.arange(0, t_end + dt, dt)
    p1, p2 = np.empty_like(t), np.empty_like(t)
    a, b, va, vb = x1, x2, v1, v2
    collided = False
    for i in range(len(t)):
        p1[i], p2[i] = a, b
        a += va * dt
        b += vb * dt
        if not collided and b - a <= 2 * radius and va > vb:
            va, vb = ((m1 - m2) * va + 2 * m2 * vb) / (m1 + m2), ((m2 - m1) * vb + 2 * m1 * va) / (m1 + m2)
            collided = True
    return {"t": t, "x1": p1, "x2": p2, "v1_after": va, "v2_after": vb}


def bounce(h0_m, e, g, t_end=5.0, dt=1 / 480):
    t = np.arange(0, t_end + dt, dt)
    y = np.empty_like(t)
    h, v = h0_m, 0.0
    for i in range(len(t)):
        y[i] = h
        v -= g * dt
        h += v * dt
        if h <= 0:
            h, v = 0.0, -v * e
    return {"t": t, "y": y, "first_drop_time": math.sqrt(2 * h0_m / g), "rebound_ratio": e ** 2}


def spring_mass(m, k, x0, t_end=5.0, dt=1 / 240):
    w = math.sqrt(k / m)
    t = np.arange(0, t_end + dt, dt)
    return {"t": t, "x": x0 * np.cos(w * t), "period": 2 * math.pi / w}


# ---------------------------------------------------------------- measurement helpers (applied to tracked video signals)

def estimate_period(t, x):
    """Period from upward zero crossings of (x - mean), with linear interpolation."""
    t, x = np.asarray(t, float), np.asarray(x, float)
    x = x - x.mean()
    idx = np.where((x[:-1] < 0) & (x[1:] >= 0))[0]
    if len(idx) < 2:
        return float("nan")
    tc = t[idx] - x[idx] * (t[idx + 1] - t[idx]) / (x[idx + 1] - x[idx])
    return float(np.mean(np.diff(tc)))


def fit_acceleration(t, s):
    """Least-squares a for s = s0 + v0 t + 0.5 a t^2."""
    t, s = np.asarray(t, float), np.asarray(s, float)
    A = np.stack([np.ones_like(t), t, 0.5 * t ** 2], axis=1)
    coef, *_ = np.linalg.lstsq(A, s, rcond=None)
    return float(coef[2])


def trajectory_rmse(pred_xy, ref_xy):
    pred, ref = np.asarray(pred_xy, float), np.asarray(ref_xy, float)
    n = min(len(pred), len(ref))
    return float(np.sqrt(np.mean(np.sum((pred[:n] - ref[:n]) ** 2, axis=1))))


def rel_error(measured, target):
    return abs(measured - target) / abs(target)

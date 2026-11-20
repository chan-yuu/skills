"""示意仿真（非论文数据）：一维双积分器 x=[位置, 速度]，输入为加速度 u，|u| ≤ UMAX。

1) track(): 跟踪“时间最优”参考（bang-bang，满输入）——中途来一阵顺风，输入已经饱和，没有余量 → 冲过终点；
   参考按 70% 推力规划时有余量，能跟住但更慢（对应原文 §II 时间最优规划器“推力降 30%”的历史）。
2) mpc(): 短时域 N=2 的二次 MPC，带输入盒约束（2 维 QP 精确解）。终端代价 Q_N 为 0（近视）或
   Riccati 解 P（= 无限时域代价到终点，即“值函数的海森”）。对应原文 §V-F 的直觉。
3) u0_of_scale(): 首个输入 u0* 随终端权重缩放 s 的变化 —— “可微 MPC”的一维直观。
"""
import numpy as np

DT = 0.1
A = np.array([[1.0, DT], [0.0, 1.0]])
B = np.array([[0.5 * DT * DT], [DT]])
UMAX = 1.0


# ---------------------------------------------------------------- 1) 时间最优跟踪
def bangbang_ref(dist, umax, T_total=None, dt=0.01):
    ts = np.sqrt(dist / umax)
    T = 2 * ts
    t = np.arange(0, (T_total or T) + 1e-9, dt)
    p = np.where(t < ts, 0.5 * umax * t ** 2,
                 np.where(t < T, dist - 0.5 * umax * (T - t) ** 2, dist))
    v = np.where(t < ts, umax * t, np.where(t < T, umax * (T - t), 0.0))
    u = np.where(t < ts, umax, np.where(t < T, -umax, 0.0))
    return t, p, v, u, T


def track(dist=4.0, plan_umax=1.0, wind=0.35, wind_t=(2.2, 3.6), T_total=6.0, dt=0.01, kp=12.0, kd=7.0):
    t, pr, vr, ur, T = bangbang_ref(dist, plan_umax, T_total, dt)
    p, v = 0.0, 0.0
    P, V, U, D = [], [], [], []
    for i, ti in enumerate(t):
        u = ur[i] + kp * (pr[i] - p) + kd * (vr[i] - v)
        u = float(np.clip(u, -UMAX, UMAX))
        d = wind if wind_t[0] <= ti < wind_t[1] else 0.0
        P.append(p); V.append(v); U.append(u); D.append(d)
        a = u + d
        p += v * dt + 0.5 * a * dt * dt
        v += a * dt
    return dict(t=t, p=np.array(P), v=np.array(V), u=np.array(U), d=np.array(D), pr=pr, vr=vr, ur=ur, T=T)


# ---------------------------------------------------------------- 2) 短时域 MPC
QS = np.diag([1.0, 0.3])   # 阶段代价（状态）
RS = 0.2                    # 阶段代价（输入）


def riccati(Q=QS, R=RS, iters=2000):
    P = Q.copy()
    for _ in range(iters):
        K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
        P = Q + A.T @ P @ (A - B @ K)
    K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
    return P, K


P_INF, K_INF = riccati()


def _qp_mats(QN, N=2):
    """预测 x_k = A^k x0 + sum A^{k-1-j} B u_j；代价 sum_{k<N}(x_k'Qx_k + R u_k^2) + x_N' QN x_N。"""
    Sx = [np.linalg.matrix_power(A, k) for k in range(N + 1)]
    Su = []
    for k in range(N + 1):
        row = np.zeros((2, N))
        for j in range(k):
            row[:, j:j + 1] = np.linalg.matrix_power(A, k - 1 - j) @ B
        Su.append(row)
    H = np.eye(N) * RS
    F = np.zeros((N, 2))
    for k in range(1, N + 1):
        W = QN if k == N else QS
        H = H + Su[k].T @ W @ Su[k]
        F = F + Su[k].T @ W @ Sx[k]
    return H, F, Sx, Su


def box_qp(H, g, lo, hi):
    """min ½uᵀHu + gᵀu, lo ≤ u ≤ hi（维度 ≤ 3：枚举有效集，精确解）。"""
    n = len(g)
    best, bestv = None, np.inf
    import itertools
    for act in itertools.product((None, 'lo', 'hi'), repeat=n):
        fixed = {i: (lo[i] if a == 'lo' else hi[i]) for i, a in enumerate(act) if a}
        free = [i for i in range(n) if i not in fixed]
        u = np.zeros(n)
        for i, val in fixed.items():
            u[i] = val
        if free:
            Hff = H[np.ix_(free, free)]
            rhs = -g[free] - (H[np.ix_(free, list(fixed))] @ np.array(list(fixed.values())) if fixed else 0)
            u[free] = np.linalg.solve(Hff, rhs)
        if np.any(u < np.array(lo) - 1e-9) or np.any(u > np.array(hi) + 1e-9):
            continue
        val = 0.5 * u @ H @ u + g @ u
        if val < bestv:
            best, bestv = u, val
    return best


def mpc_solve(x, QN, N=2):
    H, F, Sx, Su = _qp_mats(QN, N)
    u = box_qp(2 * H, 2 * F @ x, [-UMAX] * N, [UMAX] * N)
    pred = [Sx[k] @ x + Su[k] @ u for k in range(N + 1)]
    return u, np.array(pred)


def mpc(x0=(-3.0, 0.0), QN=None, N=2, steps=120):
    QN = np.zeros((2, 2)) if QN is None else QN
    x = np.array(x0, float)
    X, U, PR = [x.copy()], [], []
    J = 0.0
    for _ in range(steps):
        u, pred = mpc_solve(x, QN, N)
        J += x @ QS @ x + RS * u[0] ** 2
        PR.append(pred)
        U.append(u[0])
        x = A @ x + B[:, 0] * u[0]
        X.append(x.copy())
    return dict(X=np.array(X), U=np.array(U), pred=PR, J=J)


def lqr_sat(x0=(-3.0, 0.0), steps=120):
    x = np.array(x0, float)
    X, U, J = [x.copy()], [], 0.0
    for _ in range(steps):
        u = float(np.clip(-(K_INF @ x)[0], -UMAX, UMAX))
        J += x @ QS @ x + RS * u ** 2
        U.append(u)
        x = A @ x + B[:, 0] * u
        X.append(x.copy())
    return dict(X=np.array(X), U=np.array(U), J=J)


# ---------------------------------------------------------------- 3) 一维直观：u0*(s)
def u0_of_scale(x, scales):
    out = []
    for s in scales:
        u, pred = mpc_solve(np.array(x, float), s * P_INF)
        out.append((u[0], pred))
    return out


if __name__ == '__main__':
    for pu in (1.0, 0.7):
        r = track(plan_umax=pu)
        print(f'plan_umax={pu}: T_ref={r["T"]:.2f}  max p={r["p"].max():.2f}  final p={r["p"][-1]:.2f}  '
              f'sat frac={np.mean(np.abs(r["u"]) > 0.999):.2f}')
        rn = track(plan_umax=pu, wind=0.0)
        print(f'   no wind: max p={rn["p"].max():.3f} final={rn["p"][-1]:.3f}')
    print('P_inf=\n', P_INF, '\nK=', K_INF)
    m0 = mpc(QN=None)
    m1 = mpc(QN=P_INF)
    l = lqr_sat()
    for name, r in (('N=2 no terminal', m0), ('N=2 + P', m1), ('LQR sat', l)):
        X = r['X']
        k = np.argmax(np.linalg.norm(X, axis=1) < 0.1) if np.any(np.linalg.norm(X, axis=1) < 0.1) else -1
        print(f'{name}: J={r["J"]:.2f}  t(|x|<0.1)={k * DT:.1f}s  umin={min(r["U"]):.2f} umax={max(r["U"]):.2f}')
    for s, (u, pr) in zip([0, 0.5, 1, 2], u0_of_scale((-3, 0), [0, 0.5, 1, 2])):
        print('s', s, 'u0', round(u, 3))

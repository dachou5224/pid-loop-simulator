import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def render_learn_tab():
    """教学标签页：PID / FOPDT 基础与读图说明"""
    st.markdown(
        '<div class="teach-card">'
        "<h3 style='margin:0 0 0.5rem 0;color:#111827;font-size:1.05rem;font-weight:600;'>"
        "闭环里三条量在干什么</h3>"
        "<p style='color:#4b5563;font-size:0.95rem;line-height:1.65;margin:0;'>"
        "<b>SP（设定值）</b>：你希望过程达到的目标；<b>PV（过程值）</b>：传感器看到的实际值；"
        "<b>MV（操纵变量）</b>：阀门开度、加热功率等控制器输出。"
        " 偏差 <code>e = SP − PV</code>，控制器根据 <code>e</code> 计算 MV，再通过被控对象影响 PV。"
        " 本页的曲线就是这三条量随时间的变化。</p></div>",
        unsafe_allow_html=True,
    )

    st.subheader("1 · P、I、D 各管什么？")
    st.markdown(
        """
| 项 | 含义（直觉） | 把滑块**调大**时常见现象 | 典型风险 |
|:---|:---|:---|:---|
| **P**（比例，$K_c$） | 按**当前**误差成比例出力 | 响应更快，但易**振荡** | 过大 → 持续振荡 |
| **I**（积分，$1/T_i$） | 把**过去**误差累积起来，消除**静差** | $T_i$ **越小**积分越强，静差小得更快 | 积分过强 → 超调大、振荡 |
| **D**（微分，$T_d$） | 看误差**变化有多快**，提前刹车 | 可**减轻超调** | 测量噪声大时，D 会把噪声放大 |

- **只用 P**：常有**余差**（PV 贴不到 SP）。  
- **加 I**：能拉掉余差，但要与 P 配合，否则易晃。  
- **加 D**：帮助“刹住”过冲，仿真里若噪声很大，你会看到 MV 抖动加剧（可开噪声 σ 体验）。
"""
    )

    st.subheader("2 · 被控过程：FOPDT 三个数")
    st.markdown(
        """
本仿真采用工程里最常见的 **一阶 + 纯滞后（FOPDT）** 近似：

- **$K_p$（过程增益）**：MV 每增加 1，稳态 PV 大约增加多少——**放大倍数**。  
- **$\\tau$（Lag，时间常数）**：PV 有多“钝”，越大越像大惯性环节。  
- **$\\theta$（Delay，纯滞后）**：阀门动了以后，PV **要等多久才开始有反应**（管道、传感器位置等）。

**直觉**：滞后越大、惯性越大，同一套 PID 越难控，需要**更小增益、更温和积分**，否则易振荡。可在主区图表下方的参数区把 **Delay** 拉大，观察 PV 振荡是否加重。
"""
    )

    st.subheader("3 · 图上的性能指标")
    st.markdown(
        """
| 指标 | 含义 | 怎么理解 |
|:---|:---|:---|
| **IAE** | 误差绝对值对时间积分 $\\int \\|e\\|dt$ | 越小通常越好，综合了“偏了多久” |
| **超调 %** | PV 超过最终 SP 的相对幅度 | 设定值阶跃时常见；过大说明太“冲” |
| **调节时间** | 进入 SP 附近 ±2% 带并维持（简化判据） | 越小越快稳定 |
| **稳态误差** | 仿真末时刻的 $e$ | PI/PID 理想无扰下常接近 0；纯 P 常有余差 |

图中浅蓝带为 **±2% 误差带**（便于看何时“基本到位”）。
"""
    )

    st.subheader("4 · 建议你怎么玩")
    st.markdown(
        """
1. 固定 **过程**（$K_p$、Lag、Delay），只动 **$K_c$**，看响应从“软”到“冲”。  
2. 把 **Delay** 从 0 提到 15~30 s，感受“难控”的过程。  
3. 对比 **P** vs **PI**：同样 $K_c$，PI 能否减小静差？  
4. 打开 **测量噪声 σ**，再开 **PID**，观察 MV 是否更抖（微分放大噪声）。  
5. 试 **斜坡 / S 形** SP：比阶跃温和，超调往往更小。
"""
    )

    with st.expander("📐 数学式（与下方仿真一致）", expanded=False):
        st.latex(r"MV(t) = K_c \left[ e(t) + \frac{1}{T_i}\int e\,dt + T_d\frac{de}{dt} \right]")
        st.latex(
            r"\frac{dPV}{dt} = \frac{K_p \cdot MV(t-\theta) - PV(t)}{\tau}"
        )
        st.caption("离散仿真步长 1 s；MV 限幅在控制器输出端；噪声加在测量值上用于算 e。")
        st.markdown(
            """
| 符号 | 含义 |
|:---|:---|
| $K_c$ | 控制器增益 |
| $T_i$ | 积分时间 (s) |
| $T_d$ | 微分时间 (s) |
| $K_p$ | 过程增益 |
| $\\tau$ | 时间常数 Lag (s) |
| $\\theta$ | 纯滞后 Delay (s) |
"""
        )


# ─── 仿真核心函数 ────────────────────────────────────────────
def simulate_pid(
    kc: float, ti: float, td: float, mode: str,
    proc_gain: float, lag: float, delay: float,
    sp_profile: str, sp_initial: float, sp_final: float, sp_change_at: float,
    sim_time: float = 300.0, dt: float = 1.0,
    noise_std: float = 0.0, mv_min: float = 0.0, mv_max: float = 100.0,
) -> dict:
    """
    FOPDT（一阶纯滞后）过程 + PID 控制器仿真
    返回包含各信号数组的字典
    """
    n = int(sim_time / dt) + 1
    delay_steps = max(0, int(round(delay / dt)))

    t   = np.linspace(0, sim_time, n)
    sp  = np.zeros(n)
    mv  = np.zeros(n)
    pv  = np.zeros(n)
    err = np.zeros(n)

    # 设定值曲线
    for i in range(n):
        frac = max(0.0, (t[i] - sp_change_at) / max(sim_time - sp_change_at, 1e-9))
        if sp_profile == "阶跃 Step":
            sp[i] = sp_initial if t[i] < sp_change_at else sp_final
        elif sp_profile == "斜坡 Ramp":
            sp[i] = sp_initial + (sp_final - sp_initial) * min(frac, 1.0)
        else:  # S形
            sp[i] = sp_initial + (sp_final - sp_initial) * (3*frac**2 - 2*frac**3) if frac <= 1 else sp_final

    mv_hist = np.zeros(n + delay_steps)   # MV历史缓冲区（用于延迟）
    pv[0]   = sp_initial                  # 初始稳态

    accum_err  = 0.0
    prev_err   = 0.0
    rng        = np.random.default_rng(42)

    for i in range(1, n):
        pv_meas = pv[i-1] + rng.normal(0, noise_std)
        err[i]  = sp[i] - pv_meas

        accum_err += err[i] * dt
        d_err = (err[i] - prev_err) / dt

        # 控制律
        p_term = kc * err[i]
        i_term = (kc / ti) * accum_err  if (mode in ("PI", "PID") and ti > 0) else 0.0
        d_term = kc * td * d_err        if (mode == "PID" and td > 0) else 0.0

        raw_mv = p_term + i_term + d_term
        mv[i]  = float(np.clip(raw_mv, mv_min, mv_max))

        mv_hist[delay_steps + i] = mv[i]
        mv_delayed = mv_hist[i]          # i 时刻取 delay_steps 步之前的 MV

        # 过程模型：一阶滞后
        pv[i] = pv[i-1] + (dt / lag) * (proc_gain * mv_delayed - pv[i-1])

        prev_err = err[i]

    return {"t": t, "sp": sp, "mv": mv, "pv": pv, "err": err}


def calc_performance(t, sp, pv, dt, sp_final):
    """计算控制性能指标"""
    # IAE（误差绝对值积分）
    iae = float(np.sum(np.abs(sp - pv)) * dt)

    # 超调量
    if sp_final != 0:
        overshoot = max(0.0, (float(np.max(pv)) - sp_final) / abs(sp_final) * 100)
    else:
        overshoot = 0.0

    # 调节时间（进入 ±2% 误差带后不再离开）
    band = 0.02 * abs(sp_final) if sp_final != 0 else 0.02
    settling_time = float(t[-1])
    for i in range(len(pv) - 1, -1, -1):
        if abs(pv[i] - sp_final) > band:
            settling_time = float(t[min(i + 1, len(t) - 1)])
            break
    else:
        settling_time = 0.0

    return iae, overshoot, settling_time



def run():
    # ─── 自定义样式（浅色，对齐 nice-ai-portal / chem_portal 阅读体验）────
    st.markdown(
        """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', system-ui, sans-serif;
        color: #1a1a1a;
    }

    /* 顶栏：白底、细边框，与门户一致 */
    .hero-block {
        background: linear-gradient(180deg, #ffffff 0%, #fafafa 100%);
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 2rem 2.25rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .hero-title {
        font-family: 'Inter', sans-serif;
        font-size: 1.85rem;
        font-weight: 700;
        color: #1a1a1a;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.02em;
    }
    .hero-sub {
        font-size: 0.95rem;
        color: #6b7280;
        margin: 0;
        line-height: 1.55;
        font-weight: 400;
    }
    .hero-badge {
        display: inline-block;
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        color: #2563eb;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        padding: 4px 10px;
        border-radius: 6px;
        margin-bottom: 0.75rem;
        letter-spacing: 0.06em;
        font-weight: 600;
    }

    /* 指标卡片：浅灰底，高对比数字 */
    .metric-row { display: flex; gap: 1rem; margin-bottom: 1.25rem; flex-wrap: wrap; }
    .metric-card {
        flex: 1;
        min-width: 120px;
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        text-align: center;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .metric-card .val {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.45rem;
        font-weight: 700;
        color: #2563eb;
        line-height: 1.2;
    }
    .metric-card .lbl {
        font-size: 0.7rem;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 6px;
        font-weight: 500;
    }
    .metric-card.good .val { color: #059669; }
    .metric-card.warn .val { color: #d97706; }
    .metric-card.bad  .val { color: #dc2626; }

    .sidebar-section {
        font-family: 'Inter', sans-serif;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #2563eb;
        border-left: 3px solid #2563eb;
        padding-left: 8px;
        margin: 1.25rem 0 0.6rem 0;
    }

    /* 侧边栏随 Streamlit 主题，仅微调强调色 */
    .stSlider > div > div > div > div { background: #2563eb !important; }
    .stButton > button {
        background: #2563eb !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1rem;
        width: 100%;
    }
    .stButton > button:hover { filter: brightness(0.95); }

    .teach-card {
        background: #f9fafb;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )


    # ─── 侧边栏：运行与 PID ────────────────────────────────────────
    with st.sidebar:
        st.markdown('<div class="sidebar-section">仿真</div>', unsafe_allow_html=True)
        run = st.button("▶  运行仿真 Run")

        st.markdown('<div class="sidebar-section">控制器 Controller</div>', unsafe_allow_html=True)
        st.caption("偏差 e = SP − PV；过程与设定在「交互仿真」里、曲线下方。")

        mode = st.selectbox(
            "控制模式 Mode",
            ["P", "PI", "PID"],
            index=1,
            help="P 有余差；PI 常用；PID 加微分，噪声大时要慎用",
        )
        kc = st.slider(
            "控制器增益 Kc",
            0.1,
            10.0,
            1.0,
            0.1,
            help="越大对同一误差输出越大，响应快但更易振荡",
        )
        ti = st.slider(
            "积分时间 Ti (s)",
            0.1,
            120.0,
            5.0,
            0.5,
            disabled=(mode == "P"),
            help="越小积分越强、静差消得快，但易与 P 打架导致振荡",
        )
        td = st.slider(
            "微分时间 Td (s)",
            0.0,
            60.0,
            0.0,
            0.5,
            disabled=(mode != "PID"),
            help="越大越能“刹车”减超调；测量噪声会被放大",
        )


    # ─── 主区域 ─────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-block">
      <div class="hero-badge">⚙ PROCESS CONTROL</div>
      <h1 class="hero-title">PID Loop Simulator</h1>
      <p class="hero-sub">基于 FOPDT 的互动式 PID 仿真 · 左侧运行并调 PID ·「交互仿真」中看图并在曲线下方调过程与设定，「教学与基础」读概念</p>
    </div>
    """, unsafe_allow_html=True)

    tab_sim, tab_learn = st.tabs(["📊 交互仿真", "📚 教学与基础"])

    with tab_sim:
        res = st.session_state.get("result")
        meta = st.session_state.get("sim_meta") or {}
        sp_final_m = float(meta.get("sp_final", 50.0))
        sp_initial_m = float(meta.get("sp_initial", 0.0))
        lag_m = float(meta.get("lag", 30.0))
        sim_time_m = float(meta.get("sim_time", 300.0))

        if res:
            t, sp, mv, pv, err = res["t"], res["sp"], res["mv"], res["pv"], res["err"]
            iae, overshoot, settling_time = calc_performance(t, sp, pv, 1.0, sp_final_m)
            ov_cls = "good" if overshoot < 5 else ("warn" if overshoot < 15 else "bad")
            st_cls = "good" if settling_time < lag_m * 3 else ("warn" if settling_time < lag_m * 5 else "bad")
            iae_max = abs(sp_final_m - sp_initial_m) * sim_time_m
            iae_cls = "good" if iae < iae_max * 0.1 else ("warn" if iae < iae_max * 0.3 else "bad")

            st.markdown(f"""
    <div class="metric-row">
      <div class="metric-card {iae_cls}">
        <div class="val">{iae:.1f}</div>
        <div class="lbl">IAE（误差积分）</div>
      </div>
      <div class="metric-card {ov_cls}">
        <div class="val">{overshoot:.1f}%</div>
        <div class="lbl">超调量 Overshoot</div>
      </div>
      <div class="metric-card {st_cls}">
        <div class="val">{settling_time:.0f}s</div>
        <div class="lbl">调节时间 Settling</div>
      </div>
      <div class="metric-card">
        <div class="val">{err[-1]:.3f}</div>
        <div class="lbl">稳态误差 SS Error</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
            st.caption(
                "IAE 越小通常越好；超调大说明「冲」；调节时间看何时进入浅蓝 ±2% 带；"
                "纯 P 常有静差，PI 可拉齐 SP。"
            )

            # Plotly 浅色主题：与白底页面一致
            COLORS = {
                "sp": "#2563eb",
                "pv": "#059669",
                "mv": "#ea580c",
                "err": "#7c3aed",
                "bg": "#ffffff",
                "grid": "#e5e7eb",
                "text": "#374151",
            }

            fig = make_subplots(
                rows=3,
                cols=1,
                shared_xaxes=True,
                vertical_spacing=0.06,
                subplot_titles=[
                    "设定值 SP  vs  过程变量 PV",
                    "操纵变量 MV（控制器输出）",
                    "误差 Error = SP − PV",
                ],
                row_heights=[0.45, 0.3, 0.25],
            )

            fig.add_trace(
                go.Scatter(x=t, y=sp, name="设定值 SP", line=dict(color=COLORS["sp"], width=2, dash="dot")),
                row=1,
                col=1,
            )
            fig.add_trace(
                go.Scatter(x=t, y=pv, name="过程变量 PV", line=dict(color=COLORS["pv"], width=2.5)),
                row=1,
                col=1,
            )

            if sp_final_m != 0:
                band = 0.02 * abs(sp_final_m)
                fig.add_hrect(
                    y0=sp_final_m - band,
                    y1=sp_final_m + band,
                    fillcolor="rgba(37,99,235,0.08)",
                    line_width=0,
                    row=1,
                    col=1,
                )

            fig.add_trace(
                go.Scatter(
                    x=t,
                    y=mv,
                    name="操纵变量 MV",
                    line=dict(color=COLORS["mv"], width=2),
                    fill="tozeroy",
                    fillcolor="rgba(234,88,12,0.12)",
                ),
                row=2,
                col=1,
            )

            fig.add_trace(
                go.Scatter(
                    x=t,
                    y=err,
                    name="误差 Error",
                    line=dict(color=COLORS["err"], width=1.5),
                    fill="tozeroy",
                    fillcolor="rgba(124,58,237,0.10)",
                ),
                row=3,
                col=1,
            )
            fig.add_hline(y=0, line_color=COLORS["sp"], line_width=0.7, line_dash="dot", row=3, col=1)

            fig.update_layout(
                height=620,
                paper_bgcolor=COLORS["bg"],
                plot_bgcolor=COLORS["bg"],
                font=dict(family="Inter", color=COLORS["text"], size=12),
                legend=dict(
                    orientation="h",
                    y=1.04,
                    x=0,
                    bgcolor="rgba(0,0,0,0)",
                    font=dict(size=11),
                ),
                margin=dict(l=10, r=10, t=60, b=10),
            )
            for i in range(1, 4):
                fig.update_xaxes(
                    row=i,
                    col=1,
                    gridcolor=COLORS["grid"],
                    zerolinecolor=COLORS["grid"],
                    showline=True,
                    linecolor=COLORS["grid"],
                )
                fig.update_yaxes(
                    row=i,
                    col=1,
                    gridcolor=COLORS["grid"],
                    zerolinecolor=COLORS["grid"],
                    showline=True,
                    linecolor=COLORS["grid"],
                )

            fig.update_xaxes(title_text="时间 Time (s)", row=3, col=1)
            for ann in fig.layout.annotations:
                ann.font.color = COLORS["text"]
                ann.font.size = 12

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("在下方设置过程与设定，并点击左侧「运行仿真」查看曲线。")

        st.divider()
        st.markdown("##### 过程 Process (FOPDT)")
        st.caption("一阶惯性 + 纯滞后；先理解 Kp/τ/θ 再调 PID。")
        proc_gain = st.slider(
            "过程增益 Kp",
            0.1,
            5.0,
            1.0,
            0.1,
            help="MV→PV 的稳态放大倍数",
        )
        lag = st.slider(
            "时间常数 Lag (s)",
            1.0,
            120.0,
            30.0,
            1.0,
            help="PV 响应有多钝，越大越慢",
        )
        delay = st.slider(
            "纯滞后 Delay (s)",
            0.0,
            60.0,
            5.0,
            0.5,
            help="MV 变化后 PV 延迟多久才动；大滞后难控",
        )

        st.markdown("##### 设定值 Setpoint")
        sp_profile = st.selectbox(
            "变化类型",
            ["阶跃 Step", "斜坡 Ramp", "S形 S-Curve"],
            help="阶跃最苛刻；斜坡/S 形更贴近缓慢改设定",
        )
        sp_initial = st.number_input("初始值", value=0.0)
        sp_final = st.number_input("目标值", value=50.0)
        sp_change_at = st.slider("变化时刻 (s)", 0.0, 100.0, 10.0, 1.0)

        st.markdown("##### 仿真设置")
        sim_time = st.slider("仿真时长 (s)", 60, 600, 300, 10, help="应覆盖 SP 变化后的过渡过程")
        noise_std = st.slider(
            "测量噪声 σ",
            0.0,
            5.0,
            0.0,
            0.1,
            help="加在 PV 测量上；有噪声时 D 项会让 MV 更抖",
        )
        mv_min = st.number_input("MV 下限", value=0.0, help="执行器/阀门行程下限")
        mv_max = st.number_input("MV 上限", value=100.0, help="执行器/阀门行程上限")

        with st.expander("📋 当前参数汇总 Parameter Summary"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**控制器 Controller**")
                st.write(f"- 模式：{mode}")
                st.write(f"- Kc = {kc}")
                st.write(f"- Ti = {ti} s")
                st.write(f"- Td = {td} s")
            with col2:
                st.markdown("**过程 Process**")
                st.write(f"- 增益 Kp = {proc_gain}")
                st.write(f"- 时间常数 Lag = {lag} s")
                st.write(f"- 纯滞后 Delay = {delay} s")
            with col3:
                st.markdown("**仿真 Simulation**")
                st.write(f"- 设定值变化：{sp_initial} → {sp_final}")
                st.write(f"- 类型：{sp_profile}")
                st.write(f"- 噪声 σ = {noise_std}")
                st.write(f"- 时长：{sim_time} s")

        if run or "result" not in st.session_state:
            st.session_state.result = simulate_pid(
                kc=kc,
                ti=ti,
                td=td,
                mode=mode,
                proc_gain=proc_gain,
                lag=lag,
                delay=delay,
                sp_profile=sp_profile,
                sp_initial=sp_initial,
                sp_final=sp_final,
                sp_change_at=sp_change_at,
                sim_time=sim_time,
                dt=1.0,
                noise_std=noise_std,
                mv_min=mv_min,
                mv_max=mv_max,
            )
            st.session_state.sim_meta = {
                "sp_final": sp_final,
                "sp_initial": sp_initial,
                "lag": lag,
                "sim_time": sim_time,
            }
            st.rerun()

    with tab_learn:
        render_learn_tab()


if __name__ == "__main__":
    st.set_page_config(
        page_title="PID Loop Simulator",
        page_icon="⚙️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    run()

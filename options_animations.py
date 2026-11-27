"""
Option payoff animations for teaching derivatives (Manim Community Edition).

Scenes in this file:
    CallPutPayoff  - long call payoff -> profit, moving S_T, break-even, morph to long put
    Straddle       - long call + long put legs adding up to a straddle
    TimeDecay      - Black-Scholes call value collapsing onto the payoff as T -> 0
    ShortCallPut   - long call mirrored into a short call, then morph to short put

Render (from the folder containing this file):
    manim -pqh options_animations.py CallPutPayoff     # 1080p, opens when done
    manim -pqh options_animations.py Straddle
    manim -pqh options_animations.py TimeDecay
    manim -pqh options_animations.py ShortCallPut
    manim -qk  options_animations.py CallPutPayoff     # 4K
    manim -ql  options_animations.py CallPutPayoff     # quick low-res preview

Videos are written to ./media/videos/options_animations/<quality>/
"""

from math import erf, exp, log, sqrt

from manim import *

# ---------------------------------------------------------------------------
# Shared settings - change these to match your lecture examples
# ---------------------------------------------------------------------------
K = 100          # strike
CALL_PREM = 8    # call premium
PUT_PREM = 6     # put premium
S_MIN, S_MAX = 60, 140


def make_axes(y_min=-20, y_max=40, y_step=10):
    ax = Axes(
        x_range=[S_MIN, S_MAX, 10],
        y_range=[y_min, y_max, y_step],
        x_length=10,
        y_length=5.2,
        axis_config={"include_numbers": True, "font_size": 22},
        tips=False,
    ).shift(DOWN * 0.6)
    labels = ax.get_axis_labels(MathTex("S_T"), Tex(r"P\&L"))
    return ax, labels


def strike_line(ax, y_min, y_max):
    line = DashedLine(ax.c2p(K, y_min), ax.c2p(K, y_max), color=GREY)
    lab = MathTex("K", font_size=30, color=GREY).next_to(ax.c2p(K, y_max), UP, buff=0.1)
    return VGroup(line, lab)


def kinked(ax, f, color, **kw):
    """Plot a piecewise-linear payoff without smoothing the kink."""
    return ax.plot(f, x_range=[S_MIN, S_MAX, 0.5], use_smoothing=False, color=color, **kw)


# ---------------------------------------------------------------------------
# Scene 1: Long call -> long put
# ---------------------------------------------------------------------------
class CallPutPayoff(Scene):
    def construct(self):
        ax, labels = make_axes()
        title = MathTex(r"\text{Long Call: }\ \max(S_T-K,\,0)-c").to_edge(UP)
        self.play(Create(ax), Write(labels), Write(title))
        self.play(FadeIn(strike_line(ax, -20, 40)))

        call_pay = kinked(ax, lambda s: max(s - K, 0), BLUE_B, stroke_opacity=0.5)
        call_pnl = kinked(ax, lambda s: max(s - K, 0) - CALL_PREM, BLUE)
        pay_lab = Tex("payoff", font_size=26, color=BLUE_B).next_to(ax.c2p(135, 35), LEFT)
        pnl_lab = Tex("profit = payoff $-$ premium", font_size=26, color=BLUE).move_to(
            ax.c2p(124, -14))

        self.play(Create(call_pay), FadeIn(pay_lab))
        self.play(TransformFromCopy(call_pay, call_pnl), FadeIn(pnl_lab))
        self.wait(0.5)

        # Moving terminal price
        s = ValueTracker(S_MIN)
        pnl = lambda: max(s.get_value() - K, 0) - CALL_PREM
        dot = always_redraw(lambda: Dot(ax.c2p(s.get_value(), pnl()), color=YELLOW))
        vline = always_redraw(lambda: DashedLine(
            ax.c2p(s.get_value(), 0), ax.c2p(s.get_value(), pnl()),
            color=YELLOW, stroke_width=2))
        readout = always_redraw(lambda: MathTex(
            rf"S_T={s.get_value():.0f}\qquad \text{{P\&L}}={pnl():+.1f}",
            font_size=32).to_corner(UR).shift(DOWN * 0.9))

        self.play(FadeIn(dot, vline, readout))
        self.play(s.animate.set_value(S_MAX), run_time=6, rate_func=linear)

        be = Dot(ax.c2p(K + CALL_PREM, 0), color=GREEN)
        be_lab = MathTex(r"\text{break-even } K+c", font_size=26, color=GREEN).next_to(
            be, DR, buff=0.1)
        self.play(FadeIn(be), Write(be_lab))
        self.wait(1.5)

        # Morph into long put
        put_title = MathTex(r"\text{Long Put: }\ \max(K-S_T,\,0)-p").to_edge(UP)
        put_pnl = kinked(ax, lambda s_: max(K - s_, 0) - PUT_PREM, RED)
        self.play(FadeOut(dot, vline, readout, be, be_lab, call_pay, pay_lab, pnl_lab))
        self.play(Transform(title, put_title), Transform(call_pnl, put_pnl), run_time=2)

        s.set_value(S_MAX)
        put_val = lambda: max(K - s.get_value(), 0) - PUT_PREM
        dot2 = always_redraw(lambda: Dot(ax.c2p(s.get_value(), put_val()), color=YELLOW))
        readout2 = always_redraw(lambda: MathTex(
            rf"S_T={s.get_value():.0f}\qquad \text{{P\&L}}={put_val():+.1f}",
            font_size=32).to_corner(UR).shift(DOWN * 0.9))
        self.play(FadeIn(dot2, readout2))
        self.play(s.animate.set_value(S_MIN), run_time=6, rate_func=linear)

        be2 = Dot(ax.c2p(K - PUT_PREM, 0), color=GREEN)
        be2_lab = MathTex(r"\text{break-even } K-p", font_size=26, color=GREEN).move_to(
            ax.c2p(114, 5))
        self.play(FadeIn(be2), Write(be2_lab))
        self.wait(2)


# ---------------------------------------------------------------------------
# Scene 2: Straddle = long call + long put
# ---------------------------------------------------------------------------
class Straddle(Scene):
    def construct(self):
        ax, labels = make_axes(y_min=-20, y_max=40)
        title = Tex("Long Straddle = Long Call + Long Put").to_edge(UP)
        self.play(Create(ax), Write(labels), Write(title))
        self.play(FadeIn(strike_line(ax, -20, 40)))

        call = kinked(ax, lambda s: max(s - K, 0) - CALL_PREM, BLUE, stroke_opacity=0.6)
        put = kinked(ax, lambda s: max(K - s, 0) - PUT_PREM, RED, stroke_opacity=0.6)
        c_lab = Tex("call", font_size=26, color=BLUE).next_to(ax.c2p(138, 30), LEFT)
        p_lab = Tex("put", font_size=26, color=RED).next_to(ax.c2p(62, 32), RIGHT)
        self.play(Create(call), FadeIn(c_lab))
        self.play(Create(put), FadeIn(p_lab))
        self.wait(0.5)

        total_prem = CALL_PREM + PUT_PREM
        straddle = kinked(ax, lambda s: abs(s - K) - total_prem, YELLOW, stroke_width=6)
        self.play(TransformFromCopy(VGroup(call, put), straddle), run_time=2)

        be_l = Dot(ax.c2p(K - total_prem, 0), color=GREEN)
        be_r = Dot(ax.c2p(K + total_prem, 0), color=GREEN)
        be_lab = MathTex(r"\text{break-even: } K \pm (c+p)", font_size=26, color=GREEN).move_to(
            ax.c2p(126, -14))
        max_loss = MathTex(r"\text{max loss} = c+p", font_size=26, color=YELLOW).next_to(
            ax.c2p(K, -total_prem), LEFT, buff=0.2)
        self.play(FadeIn(be_l, be_r), Write(be_lab), Write(max_loss))

        msg = Tex("Profits from a big move in \\emph{either} direction",
                  font_size=32).to_edge(DOWN, buff=0.15)
        self.play(Write(msg))
        self.wait(2)


# ---------------------------------------------------------------------------
# Scene 3: Black-Scholes time decay of a call
# ---------------------------------------------------------------------------
def N(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def bs_call(S, K_, T, r=0.03, sigma=0.25):
    if T <= 1e-6:
        return max(S - K_, 0)
    d1 = (log(S / K_) + (r + 0.5 * sigma ** 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    return S * N(d1) - K_ * exp(-r * T) * N(d2)


class TimeDecay(Scene):
    def construct(self):
        ax = Axes(
            x_range=[S_MIN, S_MAX, 10], y_range=[0, 45, 10],
            x_length=10, y_length=5.2,
            axis_config={"include_numbers": True, "font_size": 22}, tips=False,
        ).shift(DOWN * 0.6)
        labels = ax.get_axis_labels(MathTex("S"), Tex("Call value"))
        title = Tex("Time decay: option value $\\to$ payoff as $T \\to 0$").to_edge(UP)
        self.play(Create(ax), Write(labels), Write(title))

        payoff = kinked(ax, lambda s: max(s - K, 0), GREY_B, stroke_width=3)
        pay_lab = MathTex(r"\max(S-K,0)", font_size=26, color=GREY_B).next_to(
            ax.c2p(140, 40), RIGHT, buff=0.1)
        self.play(Create(payoff), FadeIn(pay_lab))

        T = ValueTracker(2.0)
        curve = always_redraw(lambda: ax.plot(
            lambda s: bs_call(s, K, T.get_value()),
            x_range=[S_MIN, S_MAX, 0.5], color=BLUE))
        t_lab = always_redraw(lambda: MathTex(
            rf"T = {T.get_value():.2f}\ \text{{years}}", font_size=32
        ).next_to(ax.c2p(64, 42), DR, buff=0))
        atm = always_redraw(lambda: MathTex(
            rf"\text{{ATM time value}} = {bs_call(K, K, T.get_value()):.2f}",
            font_size=30, color=BLUE).next_to(t_lab, DOWN, aligned_edge=LEFT))

        self.play(Create(curve), FadeIn(t_lab, atm))
        self.wait(0.5)
        self.play(T.animate.set_value(0.0), run_time=7, rate_func=linear)
        self.wait(2)


# ---------------------------------------------------------------------------
# Scene 4: Short call -> short put (the writer's side)
# ---------------------------------------------------------------------------
class ShortCallPut(Scene):
    def construct(self):
        y_min, y_max = -40, 20
        ax, labels = make_axes(y_min=y_min, y_max=y_max, y_step=10)
        title = MathTex(r"\text{Short Call: }\ c-\max(S_T-K,\,0)").to_edge(UP)
        self.play(Create(ax), Write(labels), Write(title))
        self.play(FadeIn(strike_line(ax, y_min, y_max)))

        # Start from the long call, then mirror it across the x-axis
        # Long call clipped at the top of the axes (y = 20)
        long_call = ax.plot(lambda s: max(s - K, 0) - CALL_PREM,
                            x_range=[S_MIN, K + CALL_PREM + y_max, 0.5],
                            use_smoothing=False, color=BLUE, stroke_opacity=0.5)
        long_lab = Tex("long call (buyer)", font_size=26, color=BLUE).move_to(ax.c2p(111, 16))
        self.play(Create(long_call), FadeIn(long_lab))
        self.wait(0.5)

        short_call = kinked(ax, lambda s: CALL_PREM - max(s - K, 0), ORANGE)
        short_lab = Tex("short call (writer)", font_size=26, color=ORANGE).move_to(
            ax.c2p(124, -36))
        mirror = Tex("Writer's P\\&L = $-$ Buyer's P\\&L", font_size=30).to_edge(
            DOWN, buff=0.15)
        self.play(TransformFromCopy(long_call, short_call), FadeIn(short_lab),
                  Write(mirror), run_time=2)
        self.wait(1)
        self.play(FadeOut(long_call, long_lab, mirror))

        # Moving terminal price
        s = ValueTracker(S_MIN)
        pnl = lambda: CALL_PREM - max(s.get_value() - K, 0)
        dot = always_redraw(lambda: Dot(ax.c2p(s.get_value(), pnl()), color=YELLOW))
        vline = always_redraw(lambda: DashedLine(
            ax.c2p(s.get_value(), 0), ax.c2p(s.get_value(), pnl()),
            color=YELLOW, stroke_width=2))
        readout = always_redraw(lambda: MathTex(
            rf"S_T={s.get_value():.0f}\qquad \text{{P\&L}}={pnl():+.1f}",
            font_size=32).to_corner(UR).shift(DOWN * 0.9))
        self.play(FadeIn(dot, vline, readout))
        self.play(s.animate.set_value(S_MAX), run_time=6, rate_func=linear)

        max_gain = MathTex(r"\text{max profit} = c", font_size=26, color=GREEN).move_to(
            ax.c2p(78, CALL_PREM + 4))
        be = Dot(ax.c2p(K + CALL_PREM, 0), color=GREEN)
        be_lab = MathTex(r"\text{break-even } K+c", font_size=26, color=GREEN).move_to(
            ax.c2p(122, 5))
        unlimited = Tex("loss unlimited as $S_T \\uparrow$", font_size=26, color=RED).move_to(
            ax.c2p(80, -25))
        self.play(Write(max_gain), FadeIn(be), Write(be_lab))
        self.play(Write(unlimited))
        self.wait(2)

        # Morph into short put
        put_title = MathTex(r"\text{Short Put: }\ p-\max(K-S_T,\,0)").to_edge(UP)
        short_put = kinked(ax, lambda s_: PUT_PREM - max(K - s_, 0), PURPLE_B)
        sp_lab = Tex("short put (writer)", font_size=26, color=PURPLE_B).move_to(
            ax.c2p(124, -36))
        self.play(FadeOut(dot, vline, readout, be, be_lab, max_gain, unlimited, short_lab))
        self.play(Transform(title, put_title), Transform(short_call, short_put),
                  FadeIn(sp_lab), run_time=2)

        s.set_value(S_MAX)
        put_val = lambda: PUT_PREM - max(K - s.get_value(), 0)
        dot2 = always_redraw(lambda: Dot(ax.c2p(s.get_value(), put_val()), color=YELLOW))
        vline2 = always_redraw(lambda: DashedLine(
            ax.c2p(s.get_value(), 0), ax.c2p(s.get_value(), put_val()),
            color=YELLOW, stroke_width=2))
        readout2 = always_redraw(lambda: MathTex(
            rf"S_T={s.get_value():.0f}\qquad \text{{P\&L}}={put_val():+.1f}",
            font_size=32).to_corner(UR).shift(DOWN * 0.9))
        self.play(FadeIn(dot2, vline2, readout2))
        self.play(s.animate.set_value(S_MIN), run_time=6, rate_func=linear)

        max_gain2 = MathTex(r"\text{max profit} = p", font_size=26, color=GREEN).move_to(
            ax.c2p(122, PUT_PREM + 4))
        be2 = Dot(ax.c2p(K - PUT_PREM, 0), color=GREEN)
        be2_lab = MathTex(r"\text{break-even } K-p", font_size=26, color=GREEN).move_to(
            ax.c2p(76, 5))
        max_loss = MathTex(r"\text{max loss} = K-p \ \text{(if } S_T=0)", font_size=26,
                           color=RED).move_to(ax.c2p(122, -20))
        self.play(Write(max_gain2), FadeIn(be2), Write(be2_lab))
        self.play(Write(max_loss))
        self.wait(2)

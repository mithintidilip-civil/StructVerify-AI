"""Plotly interactive Bending Moment Diagram (BMD) generator."""

import plotly.graph_objects as go
from typing import List, Optional


def create_moment_figure(x_coords: List[float], m_values: List[float], span: float, claimed_max_m: Optional[float] = None) -> go.Figure:
    fig = go.Figure()

    # Zero baseline
    fig.add_trace(go.Scatter(
        x=[0, span],
        y=[0, 0],
        mode="lines",
        line=dict(color="rgba(255, 255, 255, 0.25)", dash="dash"),
        name="Zero Baseline",
        hoverinfo="skip"
    ))

    # BMD Fill & Curve (Engineering convention: sagging positive plotted downwards or upwards with clear label)
    fig.add_trace(go.Scatter(
        x=x_coords,
        y=m_values,
        mode="lines",
        line=dict(color="#6D6AFF", width=3.5),
        fill="tozeroy",
        fillcolor="rgba(109, 106, 255, 0.22)",
        name="Verified Moment M(x)",
        hovertemplate="x = %{x:.2f} m<br>M = %{y:.2f} kN·m<extra></extra>"
    ))

    # Mark true maximum
    max_idx = max(range(len(m_values)), key=lambda i: abs(m_values[i])) if m_values else 0
    max_x = x_coords[max_idx] if x_coords else 0
    max_m = m_values[max_idx] if m_values else 0

    fig.add_trace(go.Scatter(
        x=[max_x],
        y=[max_m],
        mode="markers+text",
        marker=dict(size=12, color="#2563EB", symbol="star"),
        text=[f"Verified Max: {max_m:.1f} kN·m"],
        textposition="top center" if max_m >= 0 else "bottom center",
        name="Verified Peak",
        hoverinfo="skip"
    ))

    # Overlay AI claimed peak if provided
    if claimed_max_m is not None and abs(claimed_max_m - max_m) > 0.01:
        fig.add_trace(go.Scatter(
            x=[max_x],
            y=[claimed_max_m],
            mode="markers+text",
            marker=dict(size=12, color="#FF6B78", symbol="x"),
            text=[f"AI Claimed: {claimed_max_m:.1f} kN·m (Discrepancy)"],
            textposition="top center" if claimed_max_m >= max_m else "bottom center",
            name="AI Claim",
            hoverinfo="skip"
        ))

    fig.update_layout(
        title=dict(
            text="<b>Bending Moment Diagram (BMD)</b>",
            font=dict(color="#6D6AFF", size=16)
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        xaxis=dict(
            title="Beam Position x (m)",
            gridcolor="rgba(255, 255, 255, 0.08)",
            color="#475569"
        ),
        yaxis=dict(
            title="Bending Moment M (kN·m)",
            gridcolor="rgba(255, 255, 255, 0.08)",
            color="#475569"
        ),
        height=320,
        margin=dict(l=50, r=40, t=50, b=40),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#475569", size=11)
        )
    )
    return fig


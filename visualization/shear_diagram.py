"""Plotly interactive Shear Force Diagram (SFD) generator."""

import plotly.graph_objects as go
from typing import List


def create_shear_figure(x_coords: List[float], v_values: List[float], span: float) -> go.Figure:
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

    # SFD Fill & Curve
    fig.add_trace(go.Scatter(
        x=x_coords,
        y=v_values,
        mode="lines",
        line=dict(color="#16A34A", width=3),
        fill="tozeroy",
        fillcolor="rgba(85, 230, 154, 0.18)",
        name="Shear Force V(x)",
        hovertemplate="x = %{x:.2f} m<br>V = %{y:.2f} kN<extra></extra>"
    ))

    max_v = max(v_values) if v_values else 0
    min_v = min(v_values) if v_values else 0

    fig.update_layout(
        title=dict(
            text="<b>Shear Force Diagram (SFD)</b>",
            font=dict(color="#16A34A", size=16)
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        xaxis=dict(
            title="Beam Position x (m)",
            gridcolor="rgba(255, 255, 255, 0.08)",
            color="#475569"
        ),
        yaxis=dict(
            title="Shear Force V (kN)",
            gridcolor="rgba(255, 255, 255, 0.08)",
            color="#475569"
        ),
        height=320,
        margin=dict(l=50, r=40, t=50, b=40),
        showlegend=False
    )
    return fig


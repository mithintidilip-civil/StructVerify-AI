"""Plotly interactive diagrams for Columns, Slabs, Frames, Foundations, and Connections."""

import plotly.graph_objects as go
import numpy as np


def create_column_buckling_figure(length: float, k: float, r_mm: float) -> go.Figure:
    fig = go.Figure()
    z = np.linspace(0, length, 100)

    # Buckled mode shapes based on K
    if abs(k - 0.5) < 0.05:
        # Fixed-Fixed
        delta = 0.08 * (1.0 - np.cos(2 * np.pi * z / length))
        name = "Fixed-Fixed (K=0.5)"
    elif abs(k - 0.7) < 0.05:
        # Fixed-Pinned
        delta = 0.12 * np.sin(np.pi * z / length) * (1.0 - z / length * 0.4)
        name = "Fixed-Pinned (K=0.7)"
    elif abs(k - 2.0) < 0.05:
        # Fixed-Free
        delta = 0.15 * (1.0 - np.cos(np.pi * z / (2 * length)))
        name = "Fixed-Free (K=2.0)"
    else:
        # Pinned-Pinned (K=1.0)
        delta = 0.12 * np.sin(np.pi * z / length)
        name = "Pinned-Pinned (K=1.0)"

    # Straight column
    fig.add_trace(go.Scatter(
        x=[0, 0], y=[0, length],
        mode="lines",
        line=dict(color="#CBD5E1", dash="dash", width=2),
        name="Undeformed Column"
    ))

    # Buckled column
    fig.add_trace(go.Scatter(
        x=delta, y=z,
        mode="lines",
        line=dict(color="#6D6AFF", width=4),
        name=f"Buckled Mode: {name}"
    ))

    fig.update_layout(
        title=dict(text=f"<b>Column Buckling Mode Shape</b> (Length = {length}m, K = {k})", font=dict(color="#6D6AFF")),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        xaxis=dict(title="Lateral Deflection u(z) [m]", gridcolor="#E2E8F0", color="#475569"),
        yaxis=dict(title="Height z (m)", gridcolor="#E2E8F0", color="#475569"),
        height=320,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig


def create_foundation_bearing_figure(b: float, p: float, qu: float) -> go.Figure:
    fig = go.Figure()
    area = b * b
    q = p / area

    categories = ["Applied Contact Pressure q", "Allowable Soil Pressure (qu/3.0)", "Ultimate Bearing Capacity qu"]
    values = [q, qu / 3.0, qu]
    colors = ["#FF6B78" if q > qu / 3.0 else "#16A34A", "#2563EB", "#FFC36D"]

    fig.add_trace(go.Bar(
        x=categories,
        y=values,
        marker=dict(color=colors),
        text=[f"{v:.1f} kPa" for v in values],
        textposition="auto"
    ))

    fig.update_layout(
        title=dict(text=f"<b>Foundation Bearing Capacity Audit</b> (Width B = {b}m, Load P = {p}kN)", font=dict(color="#FFC36D")),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        xaxis=dict(gridcolor="#E2E8F0", color="#475569"),
        yaxis=dict(title="Pressure (kPa)", gridcolor="#E2E8F0", color="#475569"),
        height=300,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig



# =========================================================================
# 3D PLOTLY STRUCTURAL ANIMATIONS (STREAMLIT & EMBEDDED)
# =========================================================================

def create_3d_building_frame_figure(lateral_sway: float = 0.05) -> go.Figure:
    """Creates an interactive 3D spatial portal frame with columns, beams, and sway."""
    fig = go.Figure()

    cols_x = [-2, 2, 2, -2]
    cols_z = [-2, -2, 2, 2]

    # Ground footings
    for cx, cz in zip(cols_x, cols_z):
        fig.add_trace(go.Mesh3d(
            x=[cx-0.4, cx+0.4, cx+0.4, cx-0.4, cx-0.4, cx+0.4, cx+0.4, cx-0.4],
            y=[cz-0.4, cz-0.4, cz+0.4, cz+0.4, cz-0.4, cz-0.4, cz+0.4, cz+0.4],
            z=[0, 0, 0, 0, 0.3, 0.3, 0.3, 0.3],
            color="#334155", opacity=0.8, name="Footing Pad"
        ))

    # Columns Level 1 (z: 0.3 to 4.0)
    for cx, cz in zip(cols_x, cols_z):
        top_x = cx + lateral_sway * 1.0
        fig.add_trace(go.Scatter3d(
            x=[cx, top_x], y=[cz, cz], z=[0.3, 4.0],
            mode="lines",
            line=dict(color="#2563EB", width=8),
            name="Steel Column L1"
        ))

    # Columns Level 2 (z: 4.0 to 7.0)
    for cx, cz in zip(cols_x, cols_z):
        base_x = cx + lateral_sway * 1.0
        top_x = cx + lateral_sway * 2.2
        fig.add_trace(go.Scatter3d(
            x=[base_x, top_x], y=[cz, cz], z=[4.0, 7.0],
            mode="lines",
            line=dict(color="#2563EB", width=7),
            name="Steel Column L2"
        ))

    # Beams Level 1 (z = 4.0)
    bx = [cols_x[0] + lateral_sway, cols_x[1] + lateral_sway, cols_x[2] + lateral_sway, cols_x[3] + lateral_sway, cols_x[0] + lateral_sway]
    bz = [cols_z[0], cols_z[1], cols_z[2], cols_z[3], cols_z[0]]
    fig.add_trace(go.Scatter3d(
        x=bx, y=bz, z=[4.0]*5,
        mode="lines+markers",
        line=dict(color="#6D6AFF", width=9),
        marker=dict(size=6, color="#16A34A"),
        name="Floor Beams L1"
    ))

    # Beams Level 2 (z = 7.0)
    bx2 = [cols_x[0] + lateral_sway*2.2, cols_x[1] + lateral_sway*2.2, cols_x[2] + lateral_sway*2.2, cols_x[3] + lateral_sway*2.2, cols_x[0] + lateral_sway*2.2]
    fig.add_trace(go.Scatter3d(
        x=bx2, y=bz, z=[7.0]*5,
        mode="lines+markers",
        line=dict(color="#6D6AFF", width=8),
        marker=dict(size=6, color="#16A34A"),
        name="Roof Beams L2"
    ))

    # Cross bracings
    fig.add_trace(go.Scatter3d(
        x=[cols_x[0], cols_x[1] + lateral_sway],
        y=[cols_z[0], cols_z[1]],
        z=[0.3, 4.0],
        mode="lines",
        line=dict(color="#FFC36D", width=4, dash="dot"),
        name="Diagonal Wind Bracing"
    ))

    fig.update_layout(
        title="<b>Interactive 3D Multi-Story Portal Frame with Lateral Sway</b>",
        scene=dict(
            xaxis=dict(title="X Span (m)", backgroundcolor="#07111C", gridcolor="#16223B"),
            yaxis=dict(title="Y Bay (m)", backgroundcolor="#07111C", gridcolor="#16223B"),
            zaxis=dict(title="Z Elevation (m)", backgroundcolor="#07111C", gridcolor="#16223B"),
            camera=dict(eye=dict(x=1.6, y=-1.8, z=1.2))
        ),
        paper_bgcolor="#FFFFFF",
        font=dict(color="#EEF5F7"),
        height=480,
        margin=dict(l=10, r=10, t=40, b=10)
    )
    return fig


def create_3d_beam_stress_figure(span: float = 6.0, delta: float = 0.4) -> go.Figure:
    """Creates a 3D deflected beam surface with von Mises stress contours."""
    fig = go.Figure()

    nx, ny = 35, 8
    x = np.linspace(-span/2, span/2, nx)
    y = np.linspace(-0.25, 0.25, ny)
    X, Y = np.meshgrid(x, y)

    # Parabolic deflection profile
    norm_x = (X + span/2) / span
    Z = -4.0 * delta * norm_x * (1.0 - norm_x)

    # Stress proportional to curvature and distance from neutral axis
    stress = np.abs(Y) * 200.0 * (1.0 - (2.0 * X / span)**2)

    fig.add_trace(go.Surface(
        x=X, y=Y, z=Z,
        surfacecolor=stress,
        colorscale="Viridis",
        colorbar=dict(title="Stress (MPa)", len=0.7),
        name="3D Deflected Flange"
    ))

    fig.update_layout(
        title="<b>3D Flexural I-Beam Stress Contours & Parabolic Sagging</b>",
        scene=dict(
            xaxis=dict(title="Span Position x (m)", backgroundcolor="#07111C", gridcolor="#16223B"),
            yaxis=dict(title="Flange Width y (m)", backgroundcolor="#07111C", gridcolor="#16223B"),
            zaxis=dict(title="Vertical Deflection z (m)", backgroundcolor="#07111C", gridcolor="#16223B"),
            camera=dict(eye=dict(x=1.8, y=-1.5, z=1.1))
        ),
        paper_bgcolor="#FFFFFF",
        font=dict(color="#EEF5F7"),
        height=450,
        margin=dict(l=10, r=10, t=40, b=10)
    )
    return fig

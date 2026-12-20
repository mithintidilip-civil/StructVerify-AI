"""Plotly interactive structural beam diagram generator."""

import plotly.graph_objects as go
from typing import Dict, Any, Optional


def create_beam_figure(span: float, w: float, beam_type: str = "simply_supported", load_type: str = "full_span_udl") -> go.Figure:
    fig = go.Figure()

    # Beam line
    fig.add_trace(go.Scatter(
        x=[0, span],
        y=[0, 0],
        mode="lines",
        line=dict(color="#2563EB", width=8),
        name="Beam Axis",
        hoverinfo="skip"
    ))

    # Supports
    if beam_type == "simply_supported":
        # Left pin
        fig.add_trace(go.Scatter(
            x=[0],
            y=[-0.08],
            mode="markers+text",
            marker=dict(symbol="triangle-up", size=24, color="#2563EB"),
            name="Pin Support A",
            text=["Pin A"],
            textposition="bottom center"
        ))
        # Right roller
        fig.add_trace(go.Scatter(
            x=[span],
            y=[-0.08],
            mode="markers+text",
            marker=dict(symbol="circle-open", size=20, line=dict(width=3, color="#2563EB")),
            name="Roller Support B",
            text=["Roller B"],
            textposition="bottom center"
        ))
    else:
        # Cantilever fixed wall
        fig.add_trace(go.Scatter(
            x=[0, 0],
            y=[-0.3, 0.3],
            mode="lines",
            line=dict(color="#2563EB", width=12),
            name="Fixed Support",
            hoverinfo="skip"
        ))

    # Distributed or Point load arrows
    if load_type == "full_span_udl":
        xs = [i * (span / 8.0) for i in range(9)]
        for x in xs:
            fig.add_annotation(
                x=x, y=0.01,
                ax=x, ay=0.35,
                xref="x", yref="y",
                axref="x", ayref="y",
                showarrow=True,
                arrowhead=2,
                arrowsize=1.2,
                arrowwidth=2,
                arrowcolor="#FF6B78"
            )
        fig.add_annotation(
            x=span / 2.0, y=0.45,
            text=f"w = {w} kN/m",
            showarrow=False,
            font=dict(color="#FF6B78", size=14, family="DM Mono")
        )
    else:
        # Point load at midspan or tip
        px = span if beam_type == "cantilever" else span / 2.0
        fig.add_annotation(
            x=px, y=0.01,
            ax=px, ay=0.45,
            xref="x", yref="y",
            axref="x", ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.5,
            arrowwidth=3,
            arrowcolor="#FF6B78"
        )
        fig.add_annotation(
            x=px, y=0.55,
            text=f"P = {w} kN",
            showarrow=False,
            font=dict(color="#FF6B78", size=14, family="DM Mono")
        )

    fig.update_layout(
        title=dict(
            text=f"<b>Structural Model: {beam_type.replace('_', ' ').title()}</b> (Span = {span} m)",
            font=dict(color="#EEF5F7", size=16)
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        xaxis=dict(
            title="Span Position x (m)",
            range=[-0.5, span + 0.5],
            gridcolor="rgba(255, 255, 255, 0.08)",
            color="#475569"
        ),
        yaxis=dict(
            showticklabels=False,
            range=[-0.4, 0.7],
            zeroline=False,
            showgrid=False
        ),
        height=320,
        margin=dict(l=40, r=40, t=50, b=40),
        showlegend=False
    )
    return fig


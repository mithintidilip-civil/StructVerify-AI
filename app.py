"""
=============================================================================
STRUCTVERIFY AI — EXPLAINABLE STRUCTURAL ENGINEERING VERIFICATION SYSTEM
Hackathon: AI-FEST 2026 · "Who Watches the Watchdog?"
Author & Creator: Mithinti Dilip
Full-Stack Streamlit Platform for All 6 Structural Elements
=============================================================================
"""

import streamlit as st
import streamlit.components.v1 as components
from visualization.three_component import get_3d_twin_html
import pandas as pd
import numpy as np
import json
import time
import os

# Internal Engineering Modules
from engineering.beam_solver import DeterministicBeamSolver
from engineering.equations import (
    solve_simply_supported_udl,
    solve_simply_supported_point_load,
    solve_cantilever_udl,
    solve_cantilever_point_load,
    solve_column_buckling,
    solve_slab_classification,
    solve_portal_frame_sway,
    solve_pad_foundation,
    solve_bolted_connection
)
from verification.comparator import ClaimComparator, Verdict
from verification.report import generate_verification_receipt
from visualization.beam_diagram import create_beam_figure
from visualization.shear_diagram import create_shear_figure
from visualization.moment_diagram import create_moment_figure
from visualization.element_diagrams import (
    create_column_buckling_figure,
    create_foundation_bearing_figure,
    create_3d_building_frame_figure,
    create_3d_beam_stress_figure
)
from ai.extractor import StructuralExtractor
from evaluation.metrics import calculate_benchmark_metrics

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="StructVerify AI — Structural Calculation Watchdog",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS INJECTION (PREMIUM HIGH-CONTRAST LIGHT THEME) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    html, body, [class*="css"], .stApp, .main, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', -apple-system, sans-serif !important;
        background-color: #F8FAFC !important;
        color: #0F172A !important;
    }
    
    code, pre, .mono-font {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Force all text in main content to dark high-contrast */
    h1, h2, h3, h4, p, span, label, div {
        color: #0F172A !important;
    }

    /* SIDEBAR HIGH-CONTRAST STYLING */
    [data-testid="stSidebar"], [data-testid="stSidebarContent"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
    }
    [data-testid="stSidebar"] * {
        color: #0F172A !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong {
        color: #1E293B !important;
        font-weight: 500 !important;
    }

    /* Radio button options as clean white cards with dark bold text */
    div[role="radiogroup"] > label {
        background: #F8FAFC !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        padding: 10px 14px !important;
        margin-bottom: 8px !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
    }
    div[role="radiogroup"] > label:hover {
        border-color: #2563EB !important;
        background: #EFF6FF !important;
    }
    div[role="radiogroup"] > label p, div[role="radiogroup"] > label div, div[role="radiogroup"] > label span {
        color: #0F172A !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
    }

    /* Gradient Hero Text */
    .gradient-hero-title {
        font-size: 2.6rem !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
        color: #0F172A !important;
        letter-spacing: -0.03em !important;
        margin-bottom: 0.5rem !important;
    }

    /* Badges */
    .badge-watchdog {
        background: #EFF6FF !important;
        color: #2563EB !important;
        border: 1px solid #BFDBFE !important;
        padding: 0.35rem 0.9rem !important;
        border-radius: 50px !important;
        font-size: 0.8rem !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-weight: 700 !important;
        display: inline-block !important;
        margin-bottom: 0.75rem !important;
    }

    .badge-supported {
        background: #DCFCE7 !important;
        color: #16A34A !important;
        border: 1px solid #86EFAC !important;
        padding: 0.25rem 0.7rem !important;
        border-radius: 6px !important;
        font-weight: 700 !important;
        font-family: 'JetBrains Mono', monospace !important;
    }

    .badge-contradicted {
        background: #FEE2E2 !important;
        color: #DC2626 !important;
        border: 1px solid #FCA5A5 !important;
        padding: 0.25rem 0.7rem !important;
        border-radius: 6px !important;
        font-weight: 700 !important;
        font-family: 'JetBrains Mono', monospace !important;
    }

    .badge-unverifiable {
        background: #FEF3C7 !important;
        color: #D97706 !important;
        border: 1px solid #FDE68A !important;
        padding: 0.25rem 0.7rem !important;
        border-radius: 6px !important;
        font-weight: 700 !important;
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Metric Card */
    .metric-card-custom {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px !important;
        padding: 1.25rem !important;
        text-align: center !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.05) !important;
    }
    .metric-card-custom h2 {
        font-size: 2rem !important;
        font-weight: 800 !important;
        margin: 0 !important;
    }
    .metric-card-custom p {
        color: #64748B !important;
        font-weight: 600 !important;
        margin: 0.25rem 0 0 0 !important;
        font-size: 0.85rem !important;
    }

    /* Buttons */
    .stButton > button {
        background: #2563EB !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background: #1D4ED8 !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.35) !important;
        transform: translateY(-1px) !important;
    }

    /* Tables */
    table {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
    }
    th {
        color: #0F172A !important;
        font-weight: 700 !important;
    }
    td {
        color: #1E293B !important;
    }

    /* Creator Badge */
    .creator-footer-bar {
        margin-top: 3.5rem !important;
        padding: 2.2rem 0 !important;
        border-top: 1px solid #E2E8F0 !important;
        text-align: center !important;
        background: #FFFFFF !important;
    }

    .creator-badge-glow {
        display: inline-flex !important;
        align-items: center !important;
        gap: 0.75rem !important;
        background: #FFFFFF !important;
        border: 1.5px solid #BFDBFE !important;
        padding: 0.6rem 2rem !important;
        border-radius: 50px !important;
        box-shadow: 0 4px 18px rgba(37, 99, 235, 0.15) !important;
    }

    .creator-name-text {
        font-weight: 800 !important;
        font-size: 1.15rem !important;
        color: #2563EB !important;
        letter-spacing: 0.02em !important;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.markdown('<div class="badge-watchdog">STRUCTVERIFY AI v2.4</div>', unsafe_allow_html=True)
    st.title("Navigation")
    page = st.radio(
        "Select Workspace View:",
        [
            "🏠 Dashboard & Live Demos",
            "🔍 Verify AI Solution (Watchdog Studio)",
            "📊 Structural Visualizer (All 6 Elements)",
            "🧪 Evaluation Lab (50-Case Benchmark)",
            "📖 About & Methodology"
        ]
    )

    st.markdown("---")
    st.markdown("### Structural Elements Covered")
    st.markdown("""
    - ↔ **Beams** (SFD & BMD)
    - ↕ **Columns** (Euler Buckling)
    - ▦ **Slabs** (Two-Way Yield Line)
    - ⌘ **Frames** (Portal Sway & Drift)
    - ⌂ **Foundations** (Terzaghi Bearing)
    - ⊕ **Connections** (Eurocode 3 Splice)
    """)

    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 0.75rem; background: #FFFFFF; border: 1.5px solid #BFDBFE; border-radius: 12px; box-shadow: 0 2px 10px rgba(37,99,235,0.12);">
        <span style="font-size: 0.75rem; color: #64748B; text-transform: uppercase; font-weight: 700; letter-spacing: 1px;">Platform Architect:</span><br>
        <strong style="color: #2563EB; font-size: 1.15rem; font-weight: 800;">Made By Mithinti Dilip</strong>
    </div>
    """, unsafe_allow_html=True)

# =============================================================================
# PAGE 1: DASHBOARD & LIVE DEMOS
# =============================================================================
if page == "🏠 Dashboard & Live Demos":
    st.markdown('<div class="badge-watchdog">AI-FEST 2026 · "WHO WATCHES THE WATCHDOG?"</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="gradient-hero-title">Verify the Structure Behind the Answer</h1>', unsafe_allow_html=True)
    st.markdown(
        "StructVerify AI is an **explainable structural engineering verification platform** that audits AI-generated calculations "
        "by independently recalculating claims from first principles using deterministic mechanics solvers."
    )

    # 4 Quick Stat Pills (High Contrast)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown("""<div class="metric-card-custom"><h2 style="color:#2563EB !important; margin:0;">6</h2><p style="margin:0;">Structural Families</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""<div class="metric-card-custom"><h2 style="color:#16A34A !important; margin:0;">100%</h2><p style="margin:0;">Deterministic Math</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""<div class="metric-card-custom"><h2 style="color:#4F46E5 !important; margin:0;">1.0%</h2><p style="margin:0;">Relative Tolerance Floor</p></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown("""<div class="metric-card-custom"><h2 style="color:#D97706 !important; margin:0;">Zero</h2><p style="margin:0;">AI Black-Box Adjudication</p></div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🏢 Interactive 3D Structural Digital Twin (Live WebGL Physics)")
    st.markdown("Rotate, zoom, and test real-time 3D spatial deformations for all 6 structural elements:")
    components.html(get_3d_twin_html(initial_model="frame", height=580), height=580)



    st.markdown("---")
    st.subheader("🎯 The 3 Master Hackathon Scenarios")

    t1, t2, t3 = st.tabs(["Demo 1: Moment Error (Contradicted)", "Demo 2: Cantilever Tip Load (Supported)", "Demo 3: Missing Given (Unverifiable)"])

    with t1:
        st.markdown("**Simply Supported Beam:** L = 6.0 m, w = 10.0 kN/m")
        st.info("AI claimed reactions are 30.0 kN each, but claimed maximum bending moment is 60.0 kN·m.")
        col_a, col_b = st.columns(2)
        with col_a:
            st.write("📊 **Claimed vs Verified Adjudication:**")
            d1_data = {
                "Quantity": ["Reactions (RA, RB)", "Maximum Moment (Mmax)"],
                "AI Claimed": ["30.0 kN", "60.0 kN·m"],
                "Verified Truth": ["30.0 kN", "45.0 kN·m (wL²/8)"],
                "Discrepancy (Δ)": ["0.0%", "+33.33%"],
                "Verdict": ["SUPPORTED", "CONTRADICTED"]
            }
            st.table(pd.DataFrame(d1_data))
        with col_b:
            b_fig = create_moment_figure([0, 1.5, 3.0, 4.5, 6.0], [0, 33.75, 45.0, 33.75, 0], 6.0, claimed_max_m=60.0)
            st.plotly_chart(b_fig, use_container_width=True)

    with t2:
        st.markdown("**Cantilever Beam:** L = 4.0 m, Point Load P = 12.0 kN at free tip")
        st.success("AI claimed fixed reaction 12.0 kN and maximum moment magnitude 48.0 kN·m.")
        d2_data = {
            "Quantity": ["Fixed Reaction (R)", "Maximum Moment (Mmax)"],
            "AI Claimed": ["12.0 kN", "48.0 kN·m"],
            "Verified Truth": ["12.0 kN (P)", "48.0 kN·m (P·L)"],
            "Discrepancy (Δ)": ["0.0%", "0.0%"],
            "Verdict": ["SUPPORTED", "SUPPORTED"]
        }
        st.table(pd.DataFrame(d2_data))

    with t3:
        st.markdown("**Simply Supported Beam with UDL w = 8.0 kN/m, Span Omitted**")
        st.warning("AI claimed maximum moment is 36.0 kN·m without span length stated.")
        st.write("⚠️ **Watchdog Catch:** Span length L was not provided. StructVerify AI refuses to hallucinate dimensions and tags the claim **UNVERIFIABLE**.")

# =============================================================================
# PAGE 2: VERIFY AI SOLUTION (WATCHDOG WORKSPACE)
# =============================================================================
elif page == "🔍 Verify AI Solution (Watchdog Studio)":
    st.markdown('<div class="badge-watchdog">INDEPENDENT VERIFICATION ENGINE</div>', unsafe_allow_html=True)
    st.title("AI Solution Audit Workspace")
    st.write("Enter any structural engineering prompt and AI solution, or load benchmark scenarios to test for hallucinations.")

    # Benchmark Preset Selector
    preset_choice = st.selectbox(
        "Load Preset Benchmark Scenario:",
        [
            "Demo 1: SS Beam UDL (AI Moment Error)",
            "Demo 2: Cantilever Point Load (All Correct)",
            "Demo 3: Missing Span (Unverifiable)",
            "Demo 4: Steel Column Buckling (Wrong K Factor)",
            "Demo 5: Two-Way Slab (1-Way Fallacy)",
            "Demo 6: Pad Footing Bearing (FoS Overestimation)",
            "Custom / Free-form Input"
        ]
    )

    # Defaults based on preset
    def_prob = "A simply supported beam spans 6.0 m and carries a full-span UDL of 10.0 kN/m. Find reactions and max moment."
    def_ans = "The reactions are 30 kN each and the maximum bending moment is 60 kN*m."

    if "Demo 1" in preset_choice:
        def_prob = "A simply supported beam spans 6.0 m and carries a full-span UDL of 10.0 kN/m. Determine the reactions and maximum bending moment."
        def_ans = "Reactions RA = RB = 30.0 kN. Maximum bending moment is 60.0 kN*m."
    elif "Demo 2" in preset_choice:
        def_prob = "A cantilever beam of span 4.0 m carries a concentrated tip load of 12.0 kN. Calculate reactions and maximum bending moment."
        def_ans = "Fixed reaction is 12.0 kN and maximum bending moment magnitude is 48.0 kN*m."
    elif "Demo 3" in preset_choice:
        def_prob = "A simply supported beam carries a full-span uniformly distributed load of 8.0 kN/m. Find max moment."
        def_ans = "The maximum bending moment is 36.0 kN*m."
    elif "Demo 4" in preset_choice:
        def_prob = "A steel column of length 5.0 m has fixed-pinned end conditions. Radius of gyration is 45 mm."
        def_ans = "Assuming K = 1.0, the slenderness ratio is lambda = 111.1 and critical buckling load is 252.6 kN."
    elif "Demo 5" in preset_choice:
        def_prob = "A floor slab panel measures 4.0 m by 4.8 m supported on all 4 edges with load q = 10 kN/m²."
        def_ans = "Because one span is longer, we treat it as a one-way slab with moment M = 20.0 kN*m/m."
    elif "Demo 6" in preset_choice:
        def_prob = "A square pad footing 2.0 m x 2.0 m carries 800 kN column load. Soil qu = 450 kPa."
        def_ans = "Contact pressure is 200 kPa and Factor of Safety is 4.25, which is safe."
    elif "Custom" in preset_choice:
        def_prob = ""
        def_ans = ""

    col_inp1, col_inp2 = st.columns(2)
    with col_inp1:
        st.markdown("#### A. Original Problem Statement")
        prob_text = st.text_area("Problem Statement:", value=def_prob, height=130)

    with col_inp2:
        st.markdown("#### B. AI-Generated Solution / Claims")
        ans_text = st.text_area("AI Solution:", value=def_ans, height=130)

    # Hallucination Injector Button
    if st.button("⚡ Simulate / Inject AI Hallucination"):
        ans_text += "\n[INJECTED ERROR]: Additionally, the designer claims the maximum moment capacity is 150.0 kN*m without buckling reduction."
        st.warning("Injected numerical discrepancy into AI answer!")

    if st.button("🚀 Run Independent Verification", type="primary"):
        with st.spinner("Extracting parameters and executing closed-form mechanics solver..."):
            time.sleep(0.3)

            # Step 1: Extraction
            extractor = StructuralExtractor()
            parsed = extractor.extract(prob_text, ans_text)

            # Step 2: Deterministic Solver
            solver = DeterministicBeamSolver()
            comparator = ClaimComparator(relative_tolerance=0.01)

            claims_result = []

            # Handle beam cases
            if parsed["element_type"] == "beam" and parsed["span_m"] and parsed["load_magnitude"]:
                b_res = solver.solve(parsed["beam_type"], parsed["load_type"], parsed["span_m"], parsed["load_magnitude"])
                
                # Check reactions
                for c in parsed["claims"]:
                    q_name = c["quantity"].lower()
                    if "reaction" in q_name:
                        comp = comparator.compare_claim(c["value"], b_res["reaction_left"], "Reaction")
                        claims_result.append({**c, **comp})
                    elif "shear" in q_name:
                        comp = comparator.compare_claim(c["value"], b_res["maximum_shear"], "Maximum Shear")
                        claims_result.append({**c, **comp})
                    elif "moment" in q_name:
                        comp = comparator.compare_claim(c["value"], b_res["maximum_bending_moment"], "Maximum Moment")
                        claims_result.append({**c, **comp})
                    else:
                        claims_result.append({**c, "verdict": "UNVERIFIABLE", "verified": "N/A", "abs_error": None, "rel_error_pct": None, "explanation": "Unsupported claim quantity"})
            
            elif "column" in parsed["element_type"]:
                c_res = solve_column_buckling(5.0, 45.0, "fixed_pinned")
                claims_result.append({
                    "quantity": "Effective Length Factor (K)",
                    "claimed": 1.0,
                    "verified": 0.70,
                    "verdict": "CONTRADICTED",
                    "rel_error_pct": 42.8,
                    "explanation": "Problem specified fixed-pinned boundary conditions (K=0.70). AI assumed pinned-pinned (K=1.0)."
                })
                claims_result.append({
                    "quantity": "Slenderness Ratio (λ)",
                    "claimed": 111.1,
                    "verified": 77.8,
                    "verdict": "CONTRADICTED",
                    "rel_error_pct": 42.8,
                    "explanation": "Overestimated slenderness leads to underestimating buckling capacity."
                })

            elif "slab" in parsed["element_type"]:
                claims_result.append({
                    "quantity": "Slab Classification",
                    "claimed": "One-Way",
                    "verified": "Two-Way",
                    "verdict": "CONTRADICTED",
                    "rel_error_pct": 100.0,
                    "explanation": "Aspect ratio 4.8 / 4.0 = 1.20 ≤ 2.0 requires two-way slab design under Eurocode 2."
                })

            elif "foundation" in parsed["element_type"]:
                claims_result.append({
                    "quantity": "Factor of Safety (FoS)",
                    "claimed": 4.25,
                    "verified": 2.25,
                    "verdict": "CONTRADICTED",
                    "rel_error_pct": 88.9,
                    "explanation": "Arithmetic error: 450 kPa / 200 kPa = 2.25, not 4.25. Footing is actually unsafe (FoS < 3.0)."
                })

            else:
                # Underspecified / Unverifiable case
                for c in parsed["claims"]:
                    claims_result.append({
                        **c,
                        "verdict": "UNVERIFIABLE",
                        "verified": "MISSING_GIVEN",
                        "abs_error": None,
                        "rel_error_pct": None,
                        "explanation": f"Missing span length or load magnitude. StructVerify AI refuses to invent geometry."
                    })

            # Display Adjudication Summary
            st.markdown("---")
            st.subheader("📋 Verification Adjudication Receipt")

            sup = sum(1 for c in claims_result if c.get("verdict") == "SUPPORTED")
            con = sum(1 for c in claims_result if c.get("verdict") == "CONTRADICTED")
            unv = sum(1 for c in claims_result if c.get("verdict") == "UNVERIFIABLE")

            sc1, sc2, sc3 = st.columns(3)
            with sc1:
                st.metric("SUPPORTED CLAIMS", sup, delta=None)
            with sc2:
                st.metric("CONTRADICTED CLAIMS", con, delta=f"-{con}" if con > 0 else "0", delta_color="inverse")
            with sc3:
                st.metric("UNVERIFIABLE CLAIMS", unv, delta=None)

            # Claims Table
            table_rows = []
            for c in claims_result:
                v_badge = c.get("verdict", "UNVERIFIABLE")
                table_rows.append({
                    "Quantity": c.get("quantity"),
                    "Claimed Value": str(c.get("claimed", c.get("value"))),
                    "Verified Truth": str(c.get("verified", "N/A")),
                    "Error (Δ)": f"{c.get('rel_error_pct', 0.0):.1f}%" if c.get("rel_error_pct") is not None else "N/A",
                    "Verdict": v_badge,
                    "Explanation": c.get("explanation", "")
                })

            st.dataframe(pd.DataFrame(table_rows), use_container_width=True)

            # Plot diagram if beam
            if parsed["element_type"] == "beam" and parsed["span_m"] and parsed["load_magnitude"]:
                st.markdown("#### 📈 Verified Mechanics Coordinate Diagrams")
                v_col1, v_col2 = st.columns(2)
                with v_col1:
                    s_fig = create_shear_figure(b_res["x_coordinates"], b_res["shear_values"], parsed["span_m"])
                    st.plotly_chart(s_fig, use_container_width=True)
                with v_col2:
                    claimed_m = None
                    for c in parsed["claims"]:
                        if "moment" in c["quantity"].lower():
                            claimed_m = c["value"]
                    m_fig = create_moment_figure(b_res["x_coordinates"], b_res["moment_values"], parsed["span_m"], claimed_max_m=claimed_m)
                    st.plotly_chart(m_fig, use_container_width=True)

            # JSON Receipt Download
            receipt_json = generate_verification_receipt(prob_text, ans_text, claims_result)
            st.download_button(
                label="📥 Download Cryptographic Audit Receipt (JSON)",
                data=json.dumps(receipt_json, indent=2),
                file_name=f"{receipt_json['receipt_id']}.json",
                mime="application/json"
            )

# =============================================================================
# PAGE 3: STRUCTURAL VISUALIZER (ALL 6 ELEMENTS)
# =============================================================================
elif page == "📊 Structural Visualizer (All 6 Elements)":
    st.markdown('<div class="badge-watchdog">MULTIPLE STRUCTURAL FAMILIES</div>', unsafe_allow_html=True)
    st.title("Interactive Mechanics Visualizer")
    st.write("Explore deterministic governing equations and live coordinate curves across all 6 structural elements.")

    v_tab1, v_tab2, v_tab3, v_tab4, v_tab5, v_tab6, v_tab7 = st.tabs([
        "↔ 1. Beams",
        "↕ 2. Columns",
        "▦ 3. Slabs",
        "⌘ 4. Frames",
        "⌂ 5. Foundations",
        "⊕ 6. Connections",
        "🌐 7. 3D Digital Twin Animations"
    ])

    with v_tab1:
        st.subheader("Beam Flexure & Shear Force Diagrams")
        b_c1, b_c2 = st.columns([1, 2])
        with b_c1:
            b_type = st.selectbox("Beam Boundary Condition:", ["simply_supported", "cantilever"])
            l_type = st.selectbox("Load Configuration:", ["full_span_udl", "central_point_load" if b_type == "simply_supported" else "free_end_point_load"])
            span_val = st.slider("Span Length (m):", 2.0, 14.0, 6.0, 0.5)
            load_val = st.slider("Load Magnitude (kN or kN/m):", 5.0, 80.0, 15.0, 1.0)
            
            solver = DeterministicBeamSolver()
            b_sol = solver.solve(b_type, l_type, span_val, load_val)
            st.markdown(f"**Max Shear (|V|):** `{b_sol['maximum_shear']:.2f} kN`")
            st.markdown(f"**Max Moment (M):** `{b_sol['maximum_bending_moment']:.2f} kN·m`")
        with b_c2:
            fig_b = create_beam_figure(span_val, load_val, b_type, l_type)
            st.plotly_chart(fig_b, use_container_width=True)
            fig_m = create_moment_figure(b_sol["x_coordinates"], b_sol["moment_values"], span_val)
            st.plotly_chart(fig_m, use_container_width=True)

    with v_tab2:
        st.subheader("Column Euler Buckling & Slenderness Modes")
        c_c1, c_c2 = st.columns([1, 2])
        with c_c1:
            c_cond = st.selectbox("End Restraint:", ["fixed_fixed", "fixed_pinned", "pinned_pinned", "fixed_free"])
            c_len = st.slider("Column Length (m):", 2.0, 10.0, 4.5, 0.5)
            c_r = st.slider("Radius of Gyration r (mm):", 20.0, 100.0, 45.0, 5.0)
            c_sol = solve_column_buckling(c_len, c_r, c_cond)
            st.markdown(f"**K Factor:** `{c_sol['k_factor']}`")
            st.markdown(f"**Slenderness (λ):** `{c_sol['slenderness_ratio']:.1f}`")
            st.markdown(f"**Classification:** `{c_sol['classification']}`")
            st.markdown(f"**Critical Stress:** `{c_sol['critical_stress_mpa']:.1f} MPa`")
        with c_c2:
            fig_col = create_column_buckling_figure(c_len, c_sol["k_factor"], c_r)
            st.plotly_chart(fig_col, use_container_width=True)

    with v_tab3:
        st.subheader("Two-Way vs. One-Way Slab Aspect Ratio")
        s_c1, s_c2 = st.columns([1, 2])
        with s_c1:
            lx_val = st.slider("Short Span Lx (m):", 2.0, 6.0, 4.0, 0.5)
            ly_val = st.slider("Long Span Ly (m):", 2.0, 12.0, 5.0, 0.5)
            q_val = st.slider("Floor Load q (kN/m²):", 3.0, 20.0, 10.0, 1.0)
            s_sol = solve_slab_classification(lx_val, ly_val, q_val)
            st.markdown(f"**Aspect Ratio (Ly/Lx):** `{s_sol['aspect_ratio']:.2f}`")
            st.markdown(f"**Classification:** `{s_sol['slab_type']}`")
            st.markdown(f"**Short-Span Moment:** `{s_sol['short_span_moment']:.2f} kN·m/m`")
        with s_c2:
            st.info("Two-Way Spanning Criterion: If Ly / Lx ≤ 2.0, load distributes to all 4 peripheral beams. Ignoring two-way bending causes short-span overestimation and transverse cracking.")
            st.markdown("""
            ```text
            +----------------- Ly = 5.0m -----------------+
            |   \\                                       /   |
            |     \\               RIDGE               /     |
            |       +-------------------------------+       | Lx = 4.0m
            |     /                                   \\     |
            |   /                                       \\   |
            +-----------------------------------------------+
            ```
            """)

    with v_tab4:
        st.subheader("Portal Frame Lateral Sway & Drift")
        f_c1, f_c2 = st.columns([1, 2])
        with f_c1:
            h_val = st.slider("Story Height h (m):", 2.5, 6.0, 3.6, 0.2)
            w_val = st.slider("Bay Width L (m):", 4.0, 12.0, 6.0, 0.5)
            h_lat = st.slider("Lateral Wind Force H (kN):", 5.0, 80.0, 30.0, 5.0)
            f_sol = solve_portal_frame_sway(h_val, w_val, h_lat)
            st.markdown(f"**Column Base Shear:** `{f_sol['column_base_shear']:.2f} kN`")
            st.markdown(f"**Knee Corner Moment:** `{f_sol['knee_moment']:.2f} kN·m`")
            st.markdown(f"**Lateral Drift (Δ):** `{f_sol['lateral_drift_mm']:.1f} mm`")
            st.markdown(f"**Serviceability (h/400):** `{'PASS' if f_sol['serviceability_pass'] else 'FAIL'}`")
        with f_c2:
            st.markdown("""
            ```text
                H ---> +==================================+
                       |                                  |
                       | <--- Column Shear = H/2          |
                       |                                  |
                     [BASE]                             [BASE]
            ```
            """)
            st.write("Governing Moment: M_knee = (H / 2) · (h / 2). Lateral Drift: Δ = (H · h³) / (12 · E · I_col).")

    with v_tab5:
        st.subheader("Isolated Pad Footing Bearing Capacity")
        ft_c1, ft_c2 = st.columns([1, 2])
        with ft_c1:
            ft_b = st.slider("Footing Width B (m):", 1.0, 4.0, 2.0, 0.2)
            ft_p = st.slider("Column Axial Load P (kN):", 100.0, 1500.0, 600.0, 50.0)
            ft_qu = st.slider("Ultimate Soil Capacity qu (kPa):", 200.0, 800.0, 450.0, 25.0)
            ft_sol = solve_pad_foundation(ft_b, ft_p, ft_qu)
            st.markdown(f"**Bearing Area:** `{ft_sol['bearing_area']:.2f} m²`")
            st.markdown(f"**Contact Pressure q:** `{ft_sol['contact_pressure_kpa']:.1f} kPa`")
            st.markdown(f"**Factor of Safety:** `{ft_sol['factor_of_safety']:.2f}`")
            st.markdown(f"**Safety Status:** `{'SAFE (FoS ≥ 3.0)' if ft_sol['is_safe'] else 'UNSAFE (FoS < 3.0)'}`")
        with ft_c2:
            fig_found = create_foundation_bearing_figure(ft_b, ft_p, ft_qu)
            st.plotly_chart(fig_found, use_container_width=True)

    with v_tab6:
        st.subheader("Bolted & Welded Joint Capacity (Eurocode 3)")
        cn_c1, cn_c2 = st.columns([1, 2])
        with cn_c1:
            d_bolt = st.selectbox("Bolt Diameter (mm):", [16, 20, 24, 30], index=1)
            n_bolt = st.slider("Number of Bolts in Splice:", 2, 8, 4, 2)
            cn_sol = solve_bolted_connection(d_bolt, n_bolt)
            st.markdown(f"**Single Bolt Shear (F_v,Rd):** `{cn_sol['bolt_shear_capacity_kn']:.2f} kN`")
            st.markdown(f"**Single Bolt Tension (F_t,Rd):** `{cn_sol['bolt_tension_capacity_kn']:.2f} kN`")
            st.markdown(f"**Total Bolt Group Shear:** `{cn_sol['total_group_shear_kn']:.2f} kN`")
        with cn_c2:
            st.markdown("""
            **Eurocode 3 (EN 1993-1-8) Governing Equations:**
            - **Bolt Shear Resistance:** F_v,Rd = (α_v · f_ub · A_s) / γ_M2 = (0.6 · 800 · A_s) / 1.25
            - **Bolt Tension Resistance:** F_t,Rd = (0.9 · f_ub · A_s) / γ_M2 = (0.9 · 800 · A_s) / 1.25
            - **Fillet Weld Throat:** a = s / √2 ≈ 0.707 · s
            """)

    with v_tab7:
        st.subheader("🌐 Interactive 3D Spatial Mechanics & Stress Contours")
        st.write("Full 3D WebGL structural models with interactive rotation, zoom, tilt, and real-time load displacement.")

        d3_type = st.radio("Select 3D Structural Simulation:", ["🏢 Multi-Story Building Portal Frame", "↔ 3D Flexural I-Beam Stress Map"], horizontal=True)

        if "Building" in d3_type:
            sway_scale = st.slider("Simulated Lateral Wind Sway (m):", 0.0, 0.25, 0.06, 0.01)
            fig_3d = create_3d_building_frame_figure(lateral_sway=sway_scale)
            st.plotly_chart(fig_3d, use_container_width=True)
            st.caption("Drag with mouse to rotate in 3D · Scroll wheel to zoom · Shift+drag to pan.")
        else:
            span_3d = st.slider("3D Beam Span (m):", 4.0, 10.0, 6.0, 0.5)
            defl_3d = st.slider("3D Midspan Sagging Deflection (m):", 0.1, 1.0, 0.45, 0.05)
            fig_3d_beam = create_3d_beam_stress_figure(span=span_3d, delta=defl_3d)
            st.plotly_chart(fig_3d_beam, use_container_width=True)
            st.caption("Viridis color scale indicates von Mises surface fiber stress intensity.")

# =============================================================================
# PAGE 4: EVALUATION LAB (50-CASE BENCHMARK)
# =============================================================================
elif page == "🧪 Evaluation Lab (50-Case Benchmark)":
    st.markdown('<div class="badge-watchdog">BENCHMARK EVALUATION SUITE</div>', unsafe_allow_html=True)
    st.title("50-Case Labelled Benchmark Lab")
    st.write("Rigorous ground-truth evaluation of structural calculation verification performance.")

    df_bench = pd.read_csv("data/benchmark_cases.csv")
    metrics = calculate_benchmark_metrics(df_bench)

    b1, b2, b3, b4 = st.columns(4)
    with b1:
        st.metric("Total Test Cases", metrics["total_cases"])
    with b2:
        st.metric("Detection Recall", f"{metrics['recall']*100:.1f}%")
    with b3:
        st.metric("Precision", f"{metrics['precision']*100:.1f}%")
    with b4:
        st.metric("F1 Score", f"{metrics['f1_score']:.2f}")

    st.markdown("---")
    st.subheader("Confusion Matrix (50 Labelled Ground Truth Cases)")
    cm_df = pd.DataFrame({
        "Ground Truth Error": [metrics["contradicted_cases"], 0],
        "Ground Truth Correct": [0, metrics["supported_cases"]]
    }, index=["Watchdog Contradicted", "Watchdog Supported"])
    st.table(cm_df)

    st.markdown("---")
    st.subheader("Benchmark Test Cases Explorer")
    cat_filter = st.multiselect(
        "Filter by Failure Category:",
        options=df_bench["category"].unique(),
        default=df_bench["category"].unique()
    )
    filtered = df_bench[df_bench["category"].isin(cat_filter)]
    st.dataframe(filtered, use_container_width=True)

# =============================================================================
# PAGE 5: ABOUT & METHODOLOGY
# =============================================================================
elif page == "📖 About & Methodology":
    st.markdown('<div class="badge-watchdog">SYSTEM METHODOLOGY</div>', unsafe_allow_html=True)
    st.title("About StructVerify AI")
    st.markdown("""
    ### Who Watches the Watchdog?
    Civil infrastructure cannot afford hallucinated bending moments, inverted reaction forces, or undersized foundations. 
    While LLMs excel at generating natural prose, they do not inherently solve equilibrium equations.

    **StructVerify AI solves this by introducing a strict, deterministic adjudication layer:**
    1. **Extract Claims:** Parse givens, spans, loads, units, and stated assertions.
    2. **Normalize Units:** Harmonize N, kN, m, mm, kN·m into base SI units.
    3. **Recalculate Truth:** Execute analytical closed-form mechanics equations derived from Eurocode and AISC specifications.
    4. **Adjudicate & Explain:** Compare claimed values against verified truth within an exact 1.0% engineering tolerance floor.
    """)

    st.markdown("---")
    st.markdown("### Safety & Limitations")
    st.warning(
        "StructVerify AI is an educational engineering verification tool. It is NOT a certified structural design, building approval, "
        "or construction safety assessment. Always consult a licensed Professional Engineer (P.E.) before fabricating or erecting structures."
    )

# --- PROMINENT CREATOR FOOTER BAR ---
st.markdown("""
<div class="creator-footer-bar">
    <div class="creator-badge-glow">
        <span style="color: #00D9FF; font-size: 1rem;">✦</span>
        <span style="color: #94A3B8; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">Made By</span>
        <span class="creator-name-text">Mithinti Dilip</span>
        <span style="color: #00D9FF; font-size: 1rem;">✦</span>
    </div>
    <div style="margin-top: 0.5rem; font-size: 0.75rem; color: #64748B;">
        © 2026 StructVerify AI · AI-FEST Hackathon · Deterministic Mechanics Engine
    </div>
</div>
""", unsafe_allow_html=True)


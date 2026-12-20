# StructVerify AI — Explainable Structural Engineering Calculation Verification Platform

> **"Who Watches the Watchdog?"** — Solving the *Hallucination vs. Gravity* Paradox in Generative AI for Civil & Structural Engineering.

**Event:** AI-FEST 2026 Hackathon (AI Stream — Mahindra University)  
**Solo Creator & Lead Developer:** **Mithinti Dilip** — *M.Tech in Computer Aided Structural Engineering (2nd Year), Mahindra University*

---

## 1. Problem Statement & Core Mission

Large Language Models (LLMs) excel at generating fluent, professionally formatted engineering calculation reports. However, probabilistic neural networks have zero intrinsic awareness of Newtonian equilibrium (`ΣFx = 0`, `ΣFy = 0`, `ΣM = 0`). In structural engineering, a subtle arithmetic hallucination—such as inverting a bending moment divisor from `8` to `6` (`wL²/6` instead of `wL²/8`, a **+33.3% error**), applying simply supported formulas to cantilevers, or mixing `kN` and `N`—can lead to severe underdesign and catastrophic structural failure.

**StructVerify AI** bridges this trust divide by decoupling **language parsing** from **mathematical evaluation**:
- No AI model is ever allowed to judge or compute its own physics.
- Unstructured AI calculation claims are parsed into strict typed schemas and independently adjudicated by **deterministic closed-form structural mechanics solvers** grounded in **Indian Standards (BIS)**, **Eurocodes (CEN)**, and **AISC / ACI**.
- When essential givens (such as span length `L` or support boundary conditions) are missing, the system explicitly abstains with an **`UNVERIFIABLE`** verdict rather than guessing.

---

## 2. The 4-Stage Watchdog Pipeline

```text
[1. Dual-Stream AI Parsing] ──▶ [2. SI Unit Normalization] ──▶ [3. Closed-Form Mechanics] ──▶ [4. Precision Adjudication]
```

1. **Stage 1 — Dual-Stream AI Parsing:** Extracts givens (spans, loads, section properties, material grades `fy`, `fck`, `E`) and claimed results (`RA`, `RB`, `Mmax`, `Vmax`, `δmax`, `Pcr`) from unstructured text using Groq Cloud LLMs (`ai/extractor.py`).
2. **Stage 2 — Unit & Dimension Normalization:** Harmonizes forces (`kN → N`), lengths (`mm → m`), stresses (`MPa → Pa`), and moments (`kN·m → N·m`) into base SI units (`engineering/units.py`).
3. **Stage 3 — Closed-Form Deterministic Mechanics Solver:** Computes exact ground-truth reactions, shear force diagrams (SFD), bending moment diagrams (BMD), deflections, Euler buckling loads, slab yield-line moments, portal frame drift, footing bearing pressures, and bolted splice capacities (`engineering/beam_solver.py`, `engineering/equations.py`).
4. **Stage 4 — Precision Adjudication (1.0% Tolerance Floor):** Compares claimed values against deterministic truth (`ε = |Claimed − Truth| / Truth`) into **`SUPPORTED`** (`ε ≤ 1.0%`), **`CONTRADICTED`** (`ε > 1.0%`), or **`UNVERIFIABLE`** (`verification/comparator.py`), generating tamper-evident SHA-256 audit receipts (`verification/report.py`).

---

## 3. Deterministic Governing Equations & Code Coverage

### Analytical Closed-Form Equations Enforced by the Watchdog

| Structural Element | Governing Closed-Form Equations | Common AI Hallucination Traps Caught |
| :--- | :--- | :--- |
| **Flexural Beams** | Simply Supported UDL: `RA = RB = wL/2`, `Mmax = wL²/8`, `δmax = 5wL⁴/(384EI)`<br>Cantilever Point Load: `R = P`, `Mmax = P·L`, `δmax = PL³/(3EI)` | Divisor swaps (`wL²/6` instead of `wL²/8`, +33.3% error), missing span `L`, or applying simple-support `P/2` to cantilevers |
| **Compression Columns** | Euler Critical Buckling: `Pcr = π²·E·I / (K·L)²`, Slenderness `λ = KL/r`<br>`K = 0.5` (Fixed-Fixed), `0.7` (Fixed-Pinned), `1.0` (Pinned-Pinned), `2.0` (Cantilever) | Confusing effective length factors `K` or omitting `K²` in the denominator |
| **Two-Way RC Slabs** | Aspect ratio `Ly / Lx ≤ 2.0`, `Mx = αx·w·lx²`, `My = αy·w·lx²` | Treating two-way slabs as one-way and overestimating short-span moments |
| **Portal Frames** | Column Base Shear `V = H/2`, Knee Moment `Mknee = (H/2)·(h/2)`, Drift `Δ = H·h³/(12·E·Ic)` | Ignoring lateral sway stiffness or violating `Δ ≤ h/250` (`0.004h`) drift limits |
| **Pad Footings** | Contact Pressure `q = P / A`, Bearing `q_safe = q_ult / FoS + q`, `FoS ≥ 3.0` | Mixing footing width `B` with area `B²` or ignoring minimum geotechnical safety factor |
| **Bolted & Welded Joints** | Bolt Shear `Fv,Rd = (αv·fub·As)/γM2`, Tension `Ft,Rd = (0.9·fub·As)/γM2`, Weld Throat `a = s/√2` | Using gross bolt area instead of tensile stress area `As` or omitting `0.707·s` throat |

### Multi-Jurisdictional Building Code Standards

| Jurisdiction | Standards Covered | Key Deterministic Checks |
| :--- | :--- | :--- |
| **Indian Standards (BIS)** | **IS 800:2007**, **IS 456:2000**, **IS 1893:2016**, **IS 875:2015**, **IS 13920:2016**, **IS 6403 & IS 1904** | Steel LSM (`γ_m0 = 1.10`, `γ_mb = 1.25`, Table 6 deflection `L/300`), Concrete `Mu,lim = 0.138·fck·b·d²` (Fe 415) / `0.133·fck·b·d²` (Fe 500), Seismic `Ah = (Z/2)(I/R)(Sa/g)` & drift `Δ ≤ 0.004h`, Wind `Vz = Vb·k1·k2·k3·k4`, Shallow foundation bearing & settlement |
| **Eurocodes (CEN)** | **EN 1990**, **EN 1992-1-1**, **EN 1993-1-1**, **EN 1993-1-8**, **EN 1998-1** | Partial factors (`γ_M0 = 1.00`, `γ_c = 1.50`, `γ_s = 1.15`), Class 1/2 plastic moment resistance, bolted shear `Fv,Rd` & fillet weld throat `a = s/√2` |
| **American Standards** | **AISC 360-22**, **ACI 318-19**, **ASCE 7-22** | LRFD resistance factors (`φ_b = 0.90`, `φ_c = 0.90`), column slenderness `KL/r ≤ 200`, Whitney stress block flexural capacity |

---

## 4. Platform Workspaces & Key Capabilities

### Core Workspaces
- **3D Digital Twin Studio:** Interactive 60 FPS WebGL models (`Three.js` + `OrbitControls`) for Multi-Story Steel Portal Frames, Flexural I-Beams, Buckled Columns, Deformed Two-Way Slabs, Pad Footings, and Bolted Splice Joints with live wireframe, stress heatmap, and snapshot tools.
- **Verify AI Solution:** Real-time claim adjudication studio with preset hallucination traps, custom equation testing, and instant `SUPPORTED` / `CONTRADICTED` / `UNVERIFIABLE` verdicts.
- **6 Element Analyzers + Continuous SFD & BMD Engine:** Live `Chart.js` Shear Force and Bending Moment curves across 100 discretization nodes for Beams, Columns, Slabs, Portal Frames, Footings, and Connections.
- **Load Path & Stress Flow Tracer:** Visualizes gravity and lateral load transfer paths from slabs through beams, columns, and foundations.
- **Truss & Space Frames Lab:** Determinate 2D pin-jointed truss axial tension (`+T`) and compression (`-C`) solver with joint equilibrium checks (`ΣFx = 0, ΣFy = 0`).
- **Section Properties & Mohr's Circle:** Computes `Ix`, `Zx`, `Wpl`, `rx` and animates 2D plane stress transformations (`σ1`, `σ2`, `τ_max`).
- **Seismic & Dynamic Modal Simulator:** 3-DOF natural frequencies `ωn`, fundamental period `T1`, and seismic base shear `Vb = Cs·W`.
- **Batch Calculation Auditor:** Multi-claim verification processor for engineering calculation sheets.

### Quality, Audit & Copilot
- **Evaluation Lab (50 Cases):** Curated 50-case benchmark suite across 8 structural families achieving **50/50 passed (100% trap capture rate, 0 FP / 0 FN)**.
- **Code Compliance Matrix:** Cross-jurisdictional comparison across BIS, Eurocode, and AISC/ACI.
- **Adversarial Stress Lab:** Tests divisor hallucinations (`wL²/6` vs `wL²/8`), boundary swaps, omitted spans, and gross/net area traps.
- **Cryptographic Proof Chain & Audit Receipts:** Printable/PDF engineering verification receipts and JSON provenance exports.
- **StructVerify AI Agent Copilot:** Slide-over engineering chat assistant grounded in IS Codes, Eurocodes, and AISC 360-22.

### 3D Digital Twin Sketches (WebGL Spatial Mechanics Models)
All 6 interactive 3D models rendered in `visualizer3d.js` (`Three.js` + `OrbitControls` with 3-point studio lighting, wireframe toggle, and stress heatmaps):

1. **3D Multi-Story Steel Portal Frame (`frame`)** — Lateral wind load `H`, rigid beam-column knee connections, X-bracing, and sway drift `Δ ≤ h/250`:
```text
        H ──▶ +=======================+
             /|                      /|
            / |   Upper Roof Bay    / |
           +=======================+  |
           |  |  ╲             ╱   |  |   ◀── X-Bracing & Rigid Knee Joints
           |  +───╲───────────╱────|--+
           | /     ╲ Diaphragm     | /
           |/       ╲   Floor      |/
           +=======================+
           |  |                 |  |
           |  |    Columns      |  |      ◀── Sway Drift Δ = H·h³ / (12·E·I)
          [■][■]               [■][■]     ◀── Reinforced Base Pedestals
```

2. **3D Flexural I-Beam (`beam`)** — Uniformly distributed load `w` over span `L`, parabolic sagging deflection `δ_max = 5wL⁴/(384EI)`:
```text
           w ↓↓   ↓↓   ↓↓   ↓↓   ↓↓   ↓↓  (UDL kN/m)
          ╔═════════════════════════════╗
          ║   I-Section Flange & Web    ║ ◀── Neutral Axis & Bending Stress σ = M·y / I
          ╚═════════════════════════════╝
          ▲  ╲_______________________╱  ▲
         RA   (Parabolic Deflection δ)  RB
```

3. **3D Buckled Column (`column`)** — Axial load `P` triggering Euler half-sine lateral buckling `P_cr = π²·E·I / (K·L)²`:
```text
                     │  P (Axial Load)
                     ▼
                  ┌─────┐
                   ╲   ╱
                    ╲ ╱   ◀── Lateral Buckling Mode (KL/r)
                    ╱ ╲
                   ╱   ╲
                  └─────┘
                ═══════════  Base Plate & Anchor Bolts
```

4. **3D Deformed Two-Way Slab (`slab`)** — Aspect ratio `Ly / Lx ≤ 2.0`, perimeter edge beams, and 3D biaxial sag mesh:
```text
             ┌─────────────────────────────┐  Ly
            ╱ ╲                           ╱│
           ╱   ╲      Yield-Line         ╱ │
          ┌─────────────────────────────┐  │ Lx
          │     `.   Center Sag δ_max .'│  │
          │       `·..___________..·'   │ ╱
          └─────────────────────────────┘
```

5. **3D Isolated Pad Footing (`foundation`)** — Column axial load `P` distributed over footing area `B × B` (`q = P / A ≤ q_safe`):
```text
                   │ P (kN)
                   ▼
                 ┌───┐
                 │Col│
             ┌───┴───┴───┐
             │  RC Pad   │  B × B
             └───────────┘
              ▲  ▲  ▲  ▲   ◀── Upward Soil Bearing Pressure q (kPa)
```

6. **3D Bolted Splice Joint (`connection`)** — High-strength bolt group shear `Fv,Rd`, tension `Ft,Rd`, and fillet weld throat `a = s/√2`:
```text
         ══════╤═══════════╤══════
         Web & │  ●  ●  ●  │ Flange
         Flange│  ●  ●  ●  │ Splice
         ══════╧═══════════╧══════
                ▲ Bolt Array (EN 1993-1-8 / IS 800 Cl. 10)
```

---

## 5. Verification Benchmarks & Performance Metrics

| Metric / Capability | Verified Standard | Engineering Significance |
| :--- | :--- | :--- |
| **Adjudication Tolerance Floor** | `1.0%` Relative Error | Accommodates numerical rounding (`π ≈ 3.1416`) while catching unsafe arithmetic errors |
| **Curated Benchmark Suite** | `50 / 50` Passed (`100%`) | Zero false positives & zero false negatives (`0 FP / 0 FN`) across all 8 structural families |
| **Automated Unit Test Suite** | `9 / 9` Passed (`pytest`) | Covers beams, cantilevers, SFD/BMD discontinuities, invalid spans, and abstention |
| **LLM Extraction Latency** | `< 185 ms` Average | Powered by Groq Cloud AI inference with automatic deterministic regex fallback |
| **3D Spatial Digital Twin** | `60 FPS` WebGL (`Three.js`) | Interactive orbit, pan, zoom, wireframe, stress heatmap, and live parameter updates |

---

## 6. Technology Stack

- **Frontend 3D & Analytics:** HTML5, CSS3, Vanilla ES6+ JavaScript, **Three.js (r128)**, **OrbitControls**, **Chart.js**, **Lucide Icons**, **Canvas Confetti**
- **Backend & Deterministic Core:** **Python 3.10+**, **Streamlit**, **Pydantic**, **Plotly**, **Pandas**, **Pytest**
- **AI Extraction & Copilot:** **Groq Cloud API** (OpenAI-compatible REST endpoint) with automatic deterministic local fallback

---

## 7. Installation & Running Locally

### Option A: Interactive 3D Web Platform with High-Security Vault & Proxy (Recommended)
Run the built-in Python secure server (`server.py`) with the Windows DPAPI encrypted vault (`env_vault.py`) so your `GROQ_API_KEY` is encrypted at rest and never exposed to browsers or public users:

```bash
# 1. Configure your API key in .env
cp .env.example .env
# Edit .env and paste your real GROQ_API_KEY

# 2. Encrypt .env into Windows DPAPI vault (.env.enc) and wipe plaintext .env
py env_vault.py --lock

# 3. Start the secure local server & /api/chat proxy
py server.py
```
Open `http://127.0.0.1:8080` in your browser.

> **Multi-Layer API Security Architecture:**
> - **Encrypted Vault at Rest (`env_vault.py`):** On Windows, `--lock` encrypts `.env` into `.env.enc` using **Windows DPAPI (`CryptProtectData`)** bound to your Windows user account, overwrites plaintext `.env` with zeros, and deletes it.
> - **Zero Client-Side Secrets:** Browser JavaScript calls `/api/chat` on the same origin; no API key is ever stored in frontend JS, `localStorage`, or browser memory.
> - **Hardened Local Proxy (`server.py`):** Binds strictly to `127.0.0.1`; returns `403` for `.env`, `.env.enc`, `.git`, `.streamlit`, `*.py`, `*.enc`, `*.key`, and dotfiles; enforces origin checks, `16 KB` payload limits, model allowlists, and per-IP rate limiting (`20 req/min`).
> - **Cloud Deployment (`api/chat.js`):** Ready-to-use Vercel serverless proxy reading `GROQ_API_KEY` from encrypted Vercel Environment Variables.

### Option B: Python Streamlit Analytics App & Test Suite

```bash
# 1. Install dependencies
py -m pip install -r requirements.txt

# 2. Configure environment variables
cp .env.example .env
# Edit .env with your GROQ_API_KEY

# 3. Run automated unit tests (9/9 passing)
py -m pytest -v

# 4. Launch Streamlit application
py -m streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 8. Project Structure

```text
StructVerify-AI/
├── index.html                 # Main 3D Web Application Interface (16 Workspaces & AI Copilot)
├── styles.css                 # High-contrast technical design system & responsive layout
├── app.js                     # Reactive calculators, benchmark suite, SFD/BMD & AI Agent logic
├── visualizer3d.js            # Three.js 3D WebGL structural digital twin models
├── OrbitControls.js           # Three.js interactive 3D camera orbit controller
├── three.min.js               # Three.js WebGL graphics library (r128)
├── chart.min.js               # Chart.js continuous SFD & BMD curves engine
├── confetti.min.js            # Particle celebration engine for verified proofs
├── lucide.min.js              # Vector iconography system
├── env_vault.py               # Windows DPAPI vault (.env -> .env.enc) & secure env loader
├── server.py                  # Secure local web server + /api/chat proxy (blocks .env/dotfiles)
├── api/
│   └── chat.js                # Vercel serverless secure /api/chat proxy (server-side env key)
├── app.py                     # Streamlit Python analytics & verification application
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variables template (no secrets)
├── .streamlit/config.toml     # Streamlit server & theme configuration
├── ai/
│   └── extractor.py           # LLM-based structured claim & given extraction
├── engineering/
│   ├── beam_solver.py         # Closed-form beam mechanics solver
│   ├── equations.py           # Governing structural equilibrium & code equations
│   ├── units.py               # SI unit normalization engine
│   └── validation.py          # Boundary conditions & physical domain constraints
├── verification/
│   ├── comparator.py          # 1.0% relative tolerance floor adjudicator
│   └── report.py              # Cryptographic audit receipt generator
├── visualization/
│   ├── beam_diagram.py        # Continuous SFD/BMD curve generator
│   ├── element_diagrams.py    # Analytical 2D element diagrams
│   ├── moment_diagram.py      # Bending moment distribution plotter
│   ├── shear_diagram.py       # Shear force distribution plotter
│   └── three_component.py     # 3D spatial mechanics visualization component
├── evaluation/
│   └── metrics.py             # 50-case benchmark evaluation metrics
├── data/
│   ├── benchmark_cases.csv    # 50 curated benchmark test cases
│   └── reference_cases.csv    # Reference validation dataset
├── tests/
│   ├── test_solver.py         # Closed-form mechanics unit tests
│   └── test_verification.py   # Adjudication verdict unit tests
└── LICENSE                    # Repository license
```

---

## 9. Safety Disclaimer & Attribution

> **Disclaimer:** StructVerify AI is an educational engineering verification tool. It is **not** a substitute for a licensed Professional Engineer (P.E.) seal or statutory building approval.

**Made By Mithinti Dilip**  
*M.Tech in Computer Aided Structural Engineering (2nd Year), Mahindra University*  
AI-FEST 2026 Hackathon Solo Participant

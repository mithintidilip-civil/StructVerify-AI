"""Embedded WebGL Three.js 3D Structural Digital Twin Component for Streamlit."""

import os


def get_3d_twin_html(initial_model: str = "frame", height: int = 560) -> str:
    """Generate self-contained HTML for interactive WebGL Three.js structural models."""

    # Read offline Three.js and OrbitControls
    three_path = "three.min.js"
    orbit_path = "OrbitControls.js"
    visualizer_path = "visualizer3d.js"

    three_js = ""
    orbit_js = ""
    visualizer_js = ""

    if os.path.exists(three_path):
        with open(three_path, "r", encoding="utf-8") as f:
            three_js = f.read()

    if os.path.exists(orbit_path):
        with open(orbit_path, "r", encoding="utf-8") as f:
            orbit_js = f.read()

    if os.path.exists(visualizer_path):
        with open(visualizer_path, "r", encoding="utf-8") as f:
            visualizer_js = f.read()

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        body {{
          margin: 0;
          padding: 0;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          background: #F8FAFC;
          color: #0F172A;
          overflow: hidden;
        }}
        .twin-card {{
          background: #FFFFFF;
          border: 1px solid #E2E8F0;
          border-radius: 16px;
          overflow: hidden;
          box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.05);
          display: flex;
          flex-direction: column;
          height: {height - 20}px;
        }}
        .twin-toolbar {{
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 12px 18px;
          background: #FFFFFF;
          border-bottom: 1px solid #E2E8F0;
          flex-wrap: wrap;
          gap: 10px;
        }}
        .model-tabs {{
          display: flex;
          align-items: center;
          gap: 6px;
          flex-wrap: wrap;
        }}
        .model-btn {{
          background: #F1F5F9;
          color: #475569;
          border: 1px solid #E2E8F0;
          padding: 6px 14px;
          border-radius: 30px;
          font-size: 12px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.2s ease;
        }}
        .model-btn:hover {{
          background: #EFF6FF;
          color: #2563EB;
          border-color: #BFDBFE;
        }}
        .model-btn.active {{
          background: #2563EB;
          color: #FFFFFF;
          border-color: #2563EB;
          box-shadow: 0 2px 8px rgba(37, 99, 235, 0.3);
        }}
        .action-btns {{
          display: flex;
          align-items: center;
          gap: 6px;
        }}
        .action-btn {{
          background: #FFFFFF;
          border: 1px solid #E2E8F0;
          color: #475569;
          padding: 6px 12px;
          border-radius: 6px;
          font-size: 11.5px;
          font-weight: 600;
          cursor: pointer;
        }}
        .action-btn:hover {{
          background: #F8FAFC;
          color: #0F172A;
        }}
        .action-btn.active {{
          background: #EFF6FF;
          color: #2563EB;
          border-color: #BFDBFE;
        }}
        .viewport-box {{
          position: relative;
          flex: 1;
          background: #F8FAFC;
          overflow: hidden;
        }}
        #three-canvas-holder {{
          width: 100%;
          height: 100%;
        }}
        .hud-badge {{
          position: absolute;
          top: 14px;
          left: 14px;
          background: rgba(255, 255, 255, 0.94);
          backdrop-filter: blur(10px);
          border: 1px solid #E2E8F0;
          border-radius: 10px;
          padding: 10px 14px;
          box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
          font-size: 12px;
        }}
        .hud-title {{
          font-weight: 800;
          color: #0F172A;
          margin-bottom: 2px;
        }}
        .hud-desc {{
          color: #2563EB;
          font-size: 11px;
          font-weight: 600;
        }}
        .sliders-strip {{
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 20px;
          padding: 12px 20px;
          background: #FFFFFF;
          border-top: 1px solid #E2E8F0;
        }}
        .slider-item {{
          display: flex;
          flex-direction: column;
          gap: 4px;
        }}
        .slider-hdr {{
          display: flex;
          justify-content: space-between;
          font-size: 11.5px;
          font-weight: 600;
          color: #475569;
        }}
        .slider-ctrl {{
          -webkit-appearance: none;
          appearance: none;
          width: 100%;
          height: 5px;
          border-radius: 4px;
          background: #E2E8F0;
          outline: none;
        }}
        .slider-ctrl::-webkit-slider-thumb {{
          -webkit-appearance: none;
          appearance: none;
          width: 16px;
          height: 16px;
          border-radius: 50%;
          background: #2563EB;
          cursor: pointer;
        }}
      </style>
    </head>
    <body>
      <div class="twin-card">
        <div class="twin-toolbar">
          <div class="model-tabs">
            <button class="model-btn active model-3d-btn" data-model="frame">🏢 3D Portal Frame</button>
            <button class="model-btn model-3d-btn" data-model="beam">↔ 3D Flexural I-Beam</button>
            <button class="model-btn model-3d-btn" data-model="column">↕ 3D Buckled Column</button>
            <button class="model-btn model-3d-btn" data-model="slab">▦ 3D Deformed Slab</button>
            <button class="model-btn model-3d-btn" data-model="foundation">⌂ 3D Pad Footing</button>
            <button class="model-btn model-3d-btn" data-model="connection">⊕ 3D Bolted Joint</button>
          </div>
          <div class="action-btns">
            <button class="action-btn active" id="btn-3d-spin">⟳ Auto-Spin</button>
            <button class="action-btn" id="btn-3d-wire">◫ Wireframe</button>
            <button class="action-btn" id="btn-3d-reset">⌂ Reset</button>
          </div>
        </div>

        <div class="viewport-box">
          <div id="three-canvas-holder"></div>
          <div class="hud-badge">
            <div class="hud-title" id="stat-3d-title">Multi-Story Steel Portal Frame</div>
            <div class="hud-desc" id="stat-3d-polys">WebGL Hardware Accelerated · 60 FPS</div>
          </div>
        </div>

        <div class="sliders-strip">
          <div class="slider-item">
            <div class="slider-hdr">
              <span>Applied Load Intensity</span>
              <span id="val-3d-load" style="color:#2563EB;font-weight:700;">100%</span>
            </div>
            <input type="range" id="slider-3d-load" min="0" max="2.5" step="0.1" value="1.0" class="slider-ctrl" />
          </div>
          <div class="slider-item">
            <div class="slider-hdr">
              <span>Deflection Exaggeration Scale</span>
              <span id="val-3d-defl" style="color:#2563EB;font-weight:700;">1.0x</span>
            </div>
            <input type="range" id="slider-3d-defl" min="0.2" max="3.0" step="0.2" value="1.0" class="slider-ctrl" />
          </div>
        </div>
      </div>

      <script>
        {three_js}
      </script>
      <script>
        {orbit_js}
      </script>
      <script>
        {visualizer_js}
      </script>
    </body>
    </html>
    """
    return html_content


/**
 * STRUCTVERIFY AI — 3D INTERACTIVE STRUCTURAL DIGITAL TWIN ENGINE
 * Built with Three.js (WebGL) · Real-Time Deformations · Stress Heatmaps
 * Author: Mithinti Dilip
 */

(function () {
  'use strict';

  let container, scene, camera, renderer, controls;
  let currentModelGroup = null;
  let currentModelType = 'frame';
  let loadIntensity = 1.0;
  let deformationScale = 1.0;
  let isWireframe = false;
  let isAutoRotate = true;
  let isStressMap = true;
  let animId = null;
  let clock = new THREE.Clock();

  // Color Palette: High-Visibility Structural CAD Standards
  const colors = {
    steel: 0x2563eb,        // Primary structural steel blue
    steelBright: 0x3b82f6,  // Flange / beam steel blue
    steelDark: 0x1e293b,    // Heavy baseplates & flanges
    knee: 0xf59e0b,         // Moment knee joint safety amber
    kneeEmissive: 0xd97706, // Amber emissive glow
    concrete: 0xe2e8f0,     // Architectural footing concrete
    concreteEdge: 0x94a3b8, // Footing chamfer edge
    bolts: 0x94a3b8,        // Galvanized zinc anchor bolts
    edgeCad: 0x93c5fd,      // Crisp CAD edge outline for blue steel
    edgeDark: 0x334155,     // Edge outline for dark elements
    deckGlass: 0x38bdf8,    // Translucent cyan structural glass deck
    cyan: 0x06b6d4,         // Secondary structural members
    purlin: 0x60a5fa,       // Roof longitudinal purlins
    brace: 0x0284c7,        // Side bay X-bracing tension rods
    red: 0xef4444,          // Applied lateral/axial force vectors
    green: 0x22c55e,        // Yield stress safe zones
    grid: 0xcfd8dc          // Architectural floor datum grid
  };

  /**
   * Helper: Add crisp CAD edge lines to any mesh geometry
   */
  function addEdges(mesh, edgeColor = colors.edgeCad, threshold = 18) {
    if (!mesh || !mesh.geometry) return mesh;
    const edgesGeo = new THREE.EdgesGeometry(mesh.geometry, threshold);
    const lineMat = new THREE.LineBasicMaterial({
      color: edgeColor,
      linewidth: 1.5
    });
    const lineSegments = new THREE.LineSegments(edgesGeo, lineMat);
    mesh.add(lineSegments);
    return mesh;
  }

  function init() {
    container = document.getElementById('three-canvas-holder') || document.getElementById('three-viewport');
    if (!container) return;

    // Scene with clean light architectural studio background
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf8fafc);
    scene.fog = new THREE.FogExp2(0xf8fafc, 0.018);

    // Camera setup framed for structural portals
    const width = container.clientWidth || 800;
    const height = container.clientHeight || 500;
    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
    camera.position.set(9.5, 7.5, 12.0);

    // High-performance antialiased WebGL renderer
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // OrbitControls for natural mouse/touch inspection
    if (typeof THREE.OrbitControls !== 'undefined') {
      controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.06;
      controls.maxPolarAngle = Math.PI / 2 + 0.02; // Prevent going beneath ground datum
      controls.minDistance = 3.5;
      controls.maxDistance = 30;
      controls.target.set(0, 3.6, 0); // Focus on mid-height of frame
    }

    // =========================================================================
    // 3-POINT ARCHITECTURAL STUDIO LIGHTING (ELIMINATES ALL DARK SILHOUETTES)
    // =========================================================================
    // 1. High-ambient studio fill
    const ambientLight = new THREE.AmbientLight(0xffffff, 1.25);
    scene.add(ambientLight);

    // 2. Sky/Ground bounce hemisphere light
    const hemiLight = new THREE.HemisphereLight(0xffffff, 0xdbeafe, 0.85);
    hemiLight.position.set(0, 25, 0);
    scene.add(hemiLight);

    // 3. Key Light (Top-Right Sun)
    const keyLight = new THREE.DirectionalLight(0xffffff, 1.05);
    keyLight.position.set(12, 22, 14);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 1024;
    keyLight.shadow.mapSize.height = 1024;
    keyLight.shadow.camera.near = 0.5;
    keyLight.shadow.camera.far = 40;
    keyLight.shadow.bias = -0.0005;
    scene.add(keyLight);

    // 4. FRONT FILL LIGHT (Directly illuminates all members facing camera)
    const frontFillLight = new THREE.DirectionalLight(0xffffff, 0.95);
    frontFillLight.position.set(0, 9, 16);
    scene.add(frontFillLight);

    // 5. Back Rim Light (Crisp structural silhouette separation)
    const rimLight = new THREE.DirectionalLight(0x93c5fd, 0.6);
    rimLight.position.set(-12, 14, -12);
    scene.add(rimLight);

    // 6. Interior Soft Blue Core Light
    const coreLight = new THREE.PointLight(0x3b82f6, 0.7, 25);
    coreLight.position.set(0, 5, 0);
    scene.add(coreLight);

    // Architectural Ground Datum Grid
    const gridHelper = new THREE.GridHelper(18, 18, 0x3b82f6, 0xcfd8dc);
    gridHelper.position.y = 0;
    scene.add(gridHelper);

    // Load initial 3D Model
    loadModel('frame');

    // Event Listeners
    window.addEventListener('resize', onWindowResize);
    setupUIControls();

    // Render Loop
    animate();
  }

  function onWindowResize() {
    if (!container || !renderer || !camera) return;
    const width = container.clientWidth;
    const height = container.clientHeight;
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height);
  }

  function animate() {
    animId = requestAnimationFrame(animate);
    const time = clock.getElapsedTime();

    if (controls) controls.update();

    if (isAutoRotate && currentModelGroup) {
      currentModelGroup.rotation.y += 0.0025;
    }

    // Dynamic elastic vibrations & lateral drift based on model type
    if (currentModelGroup) {
      if (currentModelType === 'frame') {
        const sway = Math.sin(time * 2.4) * 0.06 * loadIntensity * deformationScale;
        currentModelGroup.traverse((child) => {
          if (child.userData && child.userData.storyLevel) {
            child.position.x = sway * child.userData.storyLevel;
          }
        });
      } else if (currentModelType === 'beam') {
        const bounce = Math.sin(time * 3.0) * 0.035 * loadIntensity * deformationScale;
        currentModelGroup.position.y = bounce;
      } else if (currentModelType === 'column') {
        const buckSway = Math.sin(time * 2.8) * 0.045 * loadIntensity * deformationScale;
        currentModelGroup.traverse((child) => {
          if (child.userData && child.userData.isBuckled) {
            child.scale.x = 1.0 + buckSway;
          }
        });
      }
    }

    renderer.render(scene, camera);
  }

  // =========================================================================
  // MODEL BUILDERS (3D GEOMETRY FOR ALL STRUCTURAL FAMILIES)
  // =========================================================================
  function clearCurrentModel() {
    if (currentModelGroup) {
      scene.remove(currentModelGroup);
      currentModelGroup.traverse((child) => {
        if (child.geometry) child.geometry.dispose();
        if (child.material) {
          if (Array.isArray(child.material)) {
            child.material.forEach((m) => m.dispose());
          } else {
            child.material.dispose();
          }
        }
      });
      currentModelGroup = null;
    }
  }

  // --- 1. 3D HIGH-VISIBILITY MULTI-STORY STEEL PORTAL FRAME ---
  function build3DPortalFrame(group) {
    // Structural steel column material (vibrant blue, low metalness for bright diffuse reflection)
    const colMat = new THREE.MeshStandardMaterial({
      color: colors.steel,
      metalness: 0.18,
      roughness: 0.35,
      wireframe: isWireframe
    });

    // Ring beam material
    const beamMat = new THREE.MeshStandardMaterial({
      color: colors.steelBright,
      metalness: 0.20,
      roughness: 0.35,
      wireframe: isWireframe
    });

    // Pitch gable rafter material
    const rafterMat = new THREE.MeshStandardMaterial({
      color: colors.steel,
      metalness: 0.18,
      roughness: 0.35,
      wireframe: isWireframe
    });

    // Moment knee joint gusset material (high-visibility safety amber with emissive core)
    const kneeMat = new THREE.MeshStandardMaterial({
      color: colors.knee,
      emissive: colors.kneeEmissive,
      emissiveIntensity: 0.45,
      metalness: 0.25,
      roughness: 0.25
    });

    // Foundation concrete material
    const footingMat = new THREE.MeshStandardMaterial({
      color: colors.concrete,
      roughness: 0.65,
      metalness: 0.05
    });

    // Baseplate steel material
    const baseplateMat = new THREE.MeshStandardMaterial({
      color: colors.steelDark,
      roughness: 0.4,
      metalness: 0.4
    });

    // Anchor bolt galvanized steel material
    const boltMat = new THREE.MeshStandardMaterial({
      color: colors.bolts,
      metalness: 0.6,
      roughness: 0.2
    });

    // Purlin material
    const purlinMat = new THREE.MeshStandardMaterial({
      color: colors.purlin,
      metalness: 0.25,
      roughness: 0.4
    });

    // Frame column positions (4-column spatial portal bay)
    const spanX = 4.4;
    const spanZ = 4.4;
    const halfX = spanX / 2;
    const halfZ = spanZ / 2;
    const colHeight = 4.0;
    const colW = 0.36;

    const colPositions = [
      [-halfX, -halfZ],
      [ halfX, -halfZ],
      [ halfX,  halfZ],
      [-halfX,  halfZ]
    ];

    // --- A. FOUNDATION PEDESTALS, BASEPLATES & ANCHOR BOLTS ---
    colPositions.forEach(([px, pz]) => {
      // 1. Concrete Footing Pedestal
      const footGeo = new THREE.BoxGeometry(1.3, 0.45, 1.3);
      const footing = new THREE.Mesh(footGeo, footingMat);
      footing.position.set(px, 0.225, pz);
      footing.castShadow = true;
      footing.receiveShadow = true;
      addEdges(footing, colors.concreteEdge, 25);
      group.add(footing);

      // 2. Heavy Steel Baseplate
      const plateGeo = new THREE.BoxGeometry(0.72, 0.08, 0.72);
      const baseplate = new THREE.Mesh(plateGeo, baseplateMat);
      baseplate.position.set(px, 0.49, pz);
      addEdges(baseplate, 0x475569);
      group.add(baseplate);

      // 3. 4x Anchor Bolt Studs & Hex Nuts per column
      const boltGeo = new THREE.CylinderGeometry(0.045, 0.045, 0.12, 6);
      const bOffsets = [-0.22, 0.22];
      bOffsets.forEach((bx) => {
        bOffsets.forEach((bz) => {
          const bolt = new THREE.Mesh(boltGeo, boltMat);
          bolt.position.set(px + bx, 0.58, pz + bz);
          group.add(bolt);
        });
      });
    });

    // --- B. STORY 1 COLUMNS (GROUND TO LEVEL 1) ---
    colPositions.forEach(([px, pz]) => {
      const colGeo = new THREE.BoxGeometry(colW, colHeight, colW);
      const col = new THREE.Mesh(colGeo, colMat);
      col.position.set(px, 0.53 + colHeight / 2, pz); // Y: 0.53 to 4.53
      col.castShadow = true;
      col.receiveShadow = true;
      addEdges(col, colors.edgeCad);
      group.add(col);
    });

    // --- C. STORY 1 BEAMS & SLAB DECK (INTERIOR LEVEL) ---
    const story1Group = new THREE.Group();
    story1Group.userData = { storyLevel: 1.0 };

    const beamY = 0.53 + colHeight; // 4.53m

    // Longitudinal Beams along X (Span = 4.4m)
    [-halfZ, halfZ].forEach((pz) => {
      const bGeo = new THREE.BoxGeometry(spanX, 0.35, 0.25);
      const bMesh = new THREE.Mesh(bGeo, beamMat);
      bMesh.position.set(0, beamY, pz);
      bMesh.castShadow = true;
      addEdges(bMesh, colors.edgeCad);
      story1Group.add(bMesh);
    });

    // Transverse Beams along Z (Span = 4.4m)
    [-halfX, halfX].forEach((px) => {
      const bGeo = new THREE.BoxGeometry(0.25, 0.35, spanZ);
      const bMesh = new THREE.Mesh(bGeo, beamMat);
      bMesh.position.set(px, beamY, 0);
      bMesh.castShadow = true;
      addEdges(bMesh, colors.edgeCad);
      story1Group.add(bMesh);
    });

    // Safety-Amber Moment Knee Joints (at all 4 junctions)
    colPositions.forEach(([px, pz]) => {
      const kneeGeo = new THREE.BoxGeometry(0.48, 0.48, 0.48);
      const kneeMesh = new THREE.Mesh(kneeGeo, kneeMat);
      kneeMesh.position.set(px, beamY, pz);
      addEdges(kneeMesh, 0xffedd5);
      story1Group.add(kneeMesh);
    });

    // Translucent Cyan Structural Glass Floor Deck (Crystal-clear visibility)
    const slabGeo = new THREE.BoxGeometry(spanX - 0.2, 0.08, spanZ - 0.2);
    const slabMat = new THREE.MeshStandardMaterial({
      color: colors.deckGlass,
      transparent: true,
      opacity: 0.26,
      roughness: 0.12,
      metalness: 0.15
    });
    const slab = new THREE.Mesh(slabGeo, slabMat);
    slab.position.set(0, beamY + 0.18, 0);
    addEdges(slab, 0x7dd3fc);
    story1Group.add(slab);

    group.add(story1Group);

    // --- D. STORY 2 / PITCHED GABLE ROOF STRUCTURE ---
    const story2Group = new THREE.Group();
    story2Group.userData = { storyLevel: 2.2 };

    const upperColH = 1.6;
    const eavesY = beamY + upperColH; // 4.53 + 1.6 = 6.13m
    const apexY = eavesY + 1.25;      // 7.38m (15-degree industrial pitched roof)

    // 4 Upper Eaves Column Stubs
    colPositions.forEach(([px, pz]) => {
      const col2Geo = new THREE.BoxGeometry(0.32, upperColH, 0.32);
      const col2 = new THREE.Mesh(col2Geo, colMat);
      col2.position.set(px, beamY + upperColH / 2, pz);
      col2.castShadow = true;
      addEdges(col2, colors.edgeCad);
      story2Group.add(col2);

      // Eaves Haunch Knee in safety amber
      const haunchGeo = new THREE.BoxGeometry(0.42, 0.32, 0.42);
      const haunch = new THREE.Mesh(haunchGeo, kneeMat);
      haunch.position.set(px, eavesY, pz);
      story2Group.add(haunch);
    });

    // Pitched Gable Rafters (Front and Back Frames)
    // Front Rafters (pz = halfZ) and Rear Rafters (pz = -halfZ)
    [-halfZ, halfZ].forEach((pz) => {
      const rafterLen = Math.hypot(halfX, apexY - eavesY); // Hypotenuse
      const rafterAngle = Math.atan2(apexY - eavesY, halfX);

      // Left rafter (from -halfX, eavesY to 0, apexY)
      const rLeftGeo = new THREE.BoxGeometry(rafterLen, 0.26, 0.22);
      const rLeft = new THREE.Mesh(rLeftGeo, rafterMat);
      rLeft.position.set(-halfX / 2, (eavesY + apexY) / 2, pz);
      rLeft.rotation.z = rafterAngle;
      rLeft.castShadow = true;
      addEdges(rLeft, colors.edgeCad);
      story2Group.add(rLeft);

      // Right rafter (from +halfX, eavesY to 0, apexY)
      const rRightGeo = new THREE.BoxGeometry(rafterLen, 0.26, 0.22);
      const rRight = new THREE.Mesh(rRightGeo, rafterMat);
      rRight.position.set(halfX / 2, (eavesY + apexY) / 2, pz);
      rRight.rotation.z = -rafterAngle;
      rRight.castShadow = true;
      addEdges(rRight, colors.edgeCad);
      story2Group.add(rRight);

      // Apex Crown Plate at the Ridge
      const crownGeo = new THREE.BoxGeometry(0.44, 0.34, 0.28);
      const crown = new THREE.Mesh(crownGeo, kneeMat);
      crown.position.set(0, apexY, pz);
      addEdges(crown, 0xffedd5);
      story2Group.add(crown);
    });

    // Longitudinal Ridge Purlin Beam (Connecting front and rear peak apexes)
    const ridgeGeo = new THREE.BoxGeometry(0.24, 0.24, spanZ);
    const ridgeBeam = new THREE.Mesh(ridgeGeo, purlinMat);
    ridgeBeam.position.set(0, apexY, 0);
    addEdges(ridgeBeam, colors.edgeCad);
    story2Group.add(ridgeBeam);

    // Longitudinal Mid-Slope Roof Purlins (2 on left slope, 2 on right slope)
    const midSlopeY = (eavesY + apexY) / 2;
    [-halfX / 2, halfX / 2].forEach((px) => {
      const purlinGeo = new THREE.BoxGeometry(0.18, 0.18, spanZ);
      const purlinMesh = new THREE.Mesh(purlinGeo, purlinMat);
      purlinMesh.position.set(px, midSlopeY + 0.14, 0);
      addEdges(purlinMesh, colors.edgeCad);
      story2Group.add(purlinMesh);
    });

    // --- E. SIDE-BAY TENSION X-BRACING RODS WITH TURNBUCKLE ---
    [-halfX, halfX].forEach((px) => {
      const braceMat = new THREE.MeshStandardMaterial({
        color: colors.brace,
        metalness: 0.35,
        roughness: 0.3
      });

      // Diagonal 1: (px, 0.6, -halfZ) to (px, beamY, halfZ)
      const brace1Len = Math.hypot(spanZ, beamY - 0.6);
      const brace1Geo = new THREE.CylinderGeometry(0.035, 0.035, brace1Len, 8);
      const brace1 = new THREE.Mesh(brace1Geo, braceMat);
      brace1.position.set(px, (beamY + 0.6) / 2, 0);
      brace1.rotation.x = Math.atan2(spanZ, beamY - 0.6);
      group.add(brace1);

      // Diagonal 2: (px, 0.6, halfZ) to (px, beamY, -halfZ)
      const brace2 = new THREE.Mesh(brace1Geo, braceMat);
      brace2.position.set(px, (beamY + 0.6) / 2, 0);
      brace2.rotation.x = -Math.atan2(spanZ, beamY - 0.6);
      group.add(brace2);

      // Central Tension Turnbuckle Ring
      const ringGeo = new THREE.TorusGeometry(0.12, 0.032, 8, 16);
      const ringMat = new THREE.MeshStandardMaterial({ color: colors.knee, metalness: 0.4 });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.position.set(px, (beamY + 0.6) / 2, 0);
      ring.rotation.y = Math.PI / 2;
      group.add(ring);
    });

    group.add(story2Group);

    // --- F. PROMINENT LATERAL WIND LOAD VECTOR ---
    const arrowDir = new THREE.Vector3(1, 0, 0);
    const arrowOrigin = new THREE.Vector3(-spanX - 0.8, eavesY, 0);
    const arrow = new THREE.ArrowHelper(arrowDir, arrowOrigin, 2.5, colors.red, 0.6, 0.4);
    group.add(arrow);
  }

  // --- 2. 3D FLEXURAL I-BEAM (VON MISES STRESS HEATMAP) ---
  function build3DFlexuralBeam(group) {
    const span = 8.0;
    const segments = 40;
    const depth = 0.6;
    const flangeW = 0.4;

    // Curved parabolic sagging spline
    const points = [];
    for (let i = 0; i <= segments; i++) {
      const t = i / segments;
      const x = (t - 0.5) * span;
      // Parabola: y = -4 * delta * t * (1 - t)
      const delta = 0.55 * loadIntensity * deformationScale;
      const y = -4.0 * delta * t * (1.0 - t) + 2.5;
      points.push(new THREE.Vector3(x, y, 0));
    }

    const curve = new THREE.CatmullRomCurve3(points);
    const tubeGeo = new THREE.TubeGeometry(curve, 40, 0.20, 10, false);

    // Color gradient vertices from blue (neutral axis) to red (extreme tensile fibers)
    const count = tubeGeo.attributes.position.count;
    const colorAttr = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const py = tubeGeo.attributes.position.getY(i);
      const stressNorm = Math.min(1.0, Math.abs(py - 2.5) * 3.2);
      // Interpolate Cyan (0, 0.85, 1) -> Violet -> Red
      colorAttr[i * 3 + 0] = stressNorm * 0.95;
      colorAttr[i * 3 + 1] = (1.0 - stressNorm) * 0.75;
      colorAttr[i * 3 + 2] = 1.0 - stressNorm * 0.4;
    }
    tubeGeo.setAttribute('color', new THREE.BufferAttribute(colorAttr, 3));

    const beamMat = new THREE.MeshStandardMaterial({
      vertexColors: isStressMap,
      color: isStressMap ? 0xffffff : colors.steel,
      roughness: 0.35,
      metalness: 0.20,
      wireframe: isWireframe
    });
    const beam = new THREE.Mesh(tubeGeo, beamMat);
    group.add(beam);

    // I-Beam Flange Visualizer Ribs along span
    for (let i = 0; i <= segments; i += 4) {
      const p = points[i];
      const ribGeo = new THREE.BoxGeometry(flangeW, depth, 0.10);
      const ribMat = new THREE.MeshStandardMaterial({
        color: colors.steelBright,
        metalness: 0.25,
        roughness: 0.35
      });
      const rib = new THREE.Mesh(ribGeo, ribMat);
      rib.position.set(p.x, p.y, p.z);
      addEdges(rib, colors.edgeCad);
      group.add(rib);
    }

    // Supports at ends (Pin and Roller with concrete pads)
    const leftSup = new THREE.Mesh(new THREE.ConeGeometry(0.4, 0.7, 4), new THREE.MeshStandardMaterial({ color: colors.knee }));
    leftSup.position.set(-span / 2, 2.15, 0);
    group.add(leftSup);

    const leftPad = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.2, 0.9), new THREE.MeshStandardMaterial({ color: colors.concrete }));
    leftPad.position.set(-span / 2, 1.7, 0);
    addEdges(leftPad, colors.concreteEdge);
    group.add(leftPad);

    const rightSup = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.7, 16), new THREE.MeshStandardMaterial({ color: colors.knee }));
    rightSup.rotation.x = Math.PI / 2;
    rightSup.position.set(span / 2, 2.15, 0);
    group.add(rightSup);

    const rightPad = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.2, 0.9), new THREE.MeshStandardMaterial({ color: colors.concrete }));
    rightPad.position.set(span / 2, 1.7, 0);
    addEdges(rightPad, colors.concreteEdge);
    group.add(rightPad);

    // Distributed Load Arrows along span
    for (let x = -3.2; x <= 3.2; x += 0.8) {
      const arrow = new THREE.ArrowHelper(new THREE.Vector3(0, -1, 0), new THREE.Vector3(x, 3.8, 0), 1.0, colors.red, 0.28, 0.20);
      group.add(arrow);
    }
  }

  // --- 3. 3D BUCKLING COLUMN (EULER MODE SHAPE) ---
  function build3DBucklingColumn(group) {
    const height = 6.0;
    const segments = 40;
    const points = [];

    for (let i = 0; i <= segments; i++) {
      const t = i / segments;
      const y = t * height;
      // Half sine wave buckling: u(y) = delta * sin(pi * y / L)
      const buckAmpl = 0.85 * loadIntensity * deformationScale;
      const x = buckAmpl * Math.sin(Math.PI * t);
      points.push(new THREE.Vector3(x, y + 0.4, 0));
    }

    const curve = new THREE.CatmullRomCurve3(points);
    const colGeo = new THREE.TubeGeometry(curve, 35, 0.18, 16, false);
    const colMat = new THREE.MeshStandardMaterial({
      color: colors.steelBright,
      roughness: 0.35,
      metalness: 0.22,
      wireframe: isWireframe
    });
    const colMesh = new THREE.Mesh(colGeo, colMat);
    colMesh.userData = { isBuckled: true };
    group.add(colMesh);

    // Undeformed centerline dashed line
    const lineGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0.4, 0), new THREE.Vector3(0, height + 0.4, 0)]);
    const lineMat = new THREE.LineDashedMaterial({ color: 0x94a3b8, dashSize: 0.25, gapSize: 0.15 });
    const line = new THREE.Line(lineGeo, lineMat);
    line.computeLineDistances();
    group.add(line);

    // Concrete Footing & Baseplate
    const footMat = new THREE.MeshStandardMaterial({ color: colors.concrete, roughness: 0.6 });
    const footMesh = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.4, 1.6), footMat);
    footMesh.position.set(0, 0.2, 0);
    addEdges(footMesh, colors.concreteEdge);
    group.add(footMesh);

    const basePlate = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.08, 0.9), new THREE.MeshStandardMaterial({ color: colors.steelDark }));
    basePlate.position.set(0, 0.44, 0);
    addEdges(basePlate, 0x475569);
    group.add(basePlate);

    const topCollar = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.25, 0.8), new THREE.MeshStandardMaterial({ color: colors.steelDark }));
    topCollar.position.set(0, height + 0.5, 0);
    addEdges(topCollar, 0x475569);
    group.add(topCollar);

    // Axial Load Arrow pushing down
    const pArrow = new THREE.ArrowHelper(new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, height + 2.2, 0), 1.6, colors.red, 0.45, 0.25);
    group.add(pArrow);
  }

  // --- 4. 3D DEFORMED SLAB (TWO-WAY DISH) ---
  function build3DDeformedSlab(group) {
    const sizeX = 6.0;
    const sizeZ = 6.0;
    const res = 26;

    const planeGeo = new THREE.PlaneGeometry(sizeX, sizeZ, res, res);
    planeGeo.rotateX(-Math.PI / 2);

    const pos = planeGeo.attributes.position;
    const delta = 0.75 * loadIntensity * deformationScale;

    // Apply bidirectional dishing deflection: w(x,z) = -delta * sin(pi*x/Lx) * sin(pi*z/Lz)
    for (let i = 0; i < pos.count; i++) {
      const px = pos.getX(i);
      const pz = pos.getZ(i);

      const normX = (px + sizeX / 2) / sizeX;
      const normZ = (pz + sizeZ / 2) / sizeZ;

      const defl = -delta * Math.sin(Math.PI * normX) * Math.sin(Math.PI * normZ);
      pos.setY(i, defl + 2.5);
    }
    planeGeo.computeVertexNormals();

    const slabMat = new THREE.MeshStandardMaterial({
      color: colors.steelBright,
      roughness: 0.35,
      metalness: 0.20,
      side: THREE.DoubleSide,
      wireframe: isWireframe
    });
    const slabMesh = new THREE.Mesh(planeGeo, slabMat);
    group.add(slabMesh);

    // Boundary Supporting Beams with CAD edges
    const bMat = new THREE.MeshStandardMaterial({ color: colors.steel, metalness: 0.25, roughness: 0.35 });
    const bNorth = new THREE.Mesh(new THREE.BoxGeometry(sizeX, 0.35, 0.3), bMat);
    bNorth.position.set(0, 2.5, -sizeZ / 2);
    addEdges(bNorth, colors.edgeCad);
    group.add(bNorth);

    const bSouth = new THREE.Mesh(new THREE.BoxGeometry(sizeX, 0.35, 0.3), bMat);
    bSouth.position.set(0, 2.5, sizeZ / 2);
    addEdges(bSouth, colors.edgeCad);
    group.add(bSouth);

    const bEast = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.35, sizeZ), bMat);
    bEast.position.set(sizeX / 2, 2.5, 0);
    addEdges(bEast, colors.edgeCad);
    group.add(bEast);

    const bWest = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.35, sizeZ), bMat);
    bWest.position.set(-sizeX / 2, 2.5, 0);
    addEdges(bWest, colors.edgeCad);
    group.add(bWest);
  }

  // --- 5. 3D FOUNDATION & SUBTERRANEAN STRESS BULBS ---
  function build3DFootingPressure(group) {
    // Column stub
    const colMat = new THREE.MeshStandardMaterial({ color: colors.steel, metalness: 0.22, roughness: 0.35 });
    const col = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.5, 0.6), colMat);
    col.position.set(0, 3.2, 0);
    addEdges(col, colors.edgeCad);
    group.add(col);

    // Concrete Footing Pad
    const padMat = new THREE.MeshStandardMaterial({ color: colors.concrete, roughness: 0.6, metalness: 0.05 });
    const pad = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.7, 3.2), padMat);
    pad.position.set(0, 1.6, 0);
    addEdges(pad, colors.concreteEdge);
    group.add(pad);

    // Ground plane datum wireframe
    const groundMat = new THREE.MeshBasicMaterial({ color: 0x94a3b8, wireframe: true });
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(8, 8, 8, 8), groundMat);
    ground.rotateX(-Math.PI / 2);
    ground.position.y = 1.25;
    group.add(ground);

    // Subterranean Boussinesq Stress Bulbs
    const bulbRadii = [0.9, 1.6, 2.4];
    const bulbColors = [colors.red, colors.knee, colors.green];

    bulbRadii.forEach((r, idx) => {
      const bulbGeo = new THREE.SphereGeometry(r, 20, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2);
      const bulbMat = new THREE.MeshBasicMaterial({
        color: bulbColors[idx],
        wireframe: true,
        transparent: true,
        opacity: 0.55
      });
      const bulb = new THREE.Mesh(bulbGeo, bulbMat);
      bulb.rotation.x = Math.PI;
      bulb.position.set(0, 1.25, 0);
      group.add(bulb);
    });

    // Axial Load Arrow
    const pArrow = new THREE.ArrowHelper(new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, 5.6, 0), 1.6, colors.red, 0.45, 0.25);
    group.add(pArrow);
  }

  // --- 6. 3D BOLTED MOMENT JOINT ---
  function build3DBoltedJoint(group) {
    // Column Flange & Web (Universal Column Profile)
    const steelMat = new THREE.MeshStandardMaterial({ color: colors.steel, metalness: 0.22, roughness: 0.35 });
    const flangeLeft = new THREE.Mesh(new THREE.BoxGeometry(0.14, 5.2, 1.4), steelMat);
    flangeLeft.position.set(-0.8, 2.6, 0);
    addEdges(flangeLeft, colors.edgeCad);
    group.add(flangeLeft);

    const flangeRight = new THREE.Mesh(new THREE.BoxGeometry(0.14, 5.2, 1.4), steelMat);
    flangeRight.position.set(0.8, 2.6, 0);
    addEdges(flangeRight, colors.edgeCad);
    group.add(flangeRight);

    const colWeb = new THREE.Mesh(new THREE.BoxGeometry(1.46, 5.2, 0.12), steelMat);
    colWeb.position.set(0, 2.6, 0);
    addEdges(colWeb, colors.edgeCad);
    group.add(colWeb);

    // End Plate in Safety Amber
    const plateMat = new THREE.MeshStandardMaterial({ color: colors.knee, metalness: 0.3, roughness: 0.3 });
    const endPlate = new THREE.Mesh(new THREE.BoxGeometry(0.14, 2.6, 1.1), plateMat);
    endPlate.position.set(0.88, 2.6, 0);
    addEdges(endPlate, 0xffedd5);
    group.add(endPlate);

    // Connected Universal Beam (I-Beam section)
    const beamMat = new THREE.MeshStandardMaterial({ color: colors.steelBright, metalness: 0.22, roughness: 0.35 });
    const beamFlangeTop = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.14, 1.0), beamMat);
    beamFlangeTop.position.set(2.74, 3.65, 0);
    addEdges(beamFlangeTop, colors.edgeCad);
    group.add(beamFlangeTop);

    const beamFlangeBot = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.14, 1.0), beamMat);
    beamFlangeBot.position.set(2.74, 1.55, 0);
    addEdges(beamFlangeBot, colors.edgeCad);
    group.add(beamFlangeBot);

    const beamWeb = new THREE.Mesh(new THREE.BoxGeometry(3.6, 1.96, 0.1), beamMat);
    beamWeb.position.set(2.74, 2.6, 0);
    addEdges(beamWeb, colors.edgeCad);
    group.add(beamWeb);

    // 3D Hexagonal Bolts Array
    const boltGeo = new THREE.CylinderGeometry(0.12, 0.12, 0.45, 6);
    const boltMat = new THREE.MeshStandardMaterial({ color: colors.bolts, metalness: 0.6, roughness: 0.2 });

    const boltYs = [3.5, 3.1, 2.1, 1.7];
    const boltZs = [-0.35, 0.35];

    boltYs.forEach((y) => {
      boltZs.forEach((z) => {
        const bolt = new THREE.Mesh(boltGeo, boltMat);
        bolt.rotation.z = Math.PI / 2;
        bolt.position.set(0.88, y, z);
        group.add(bolt);
      });
    });
  }

  // =========================================================================
  // MODEL LOADER & DISPATCHER
  // =========================================================================
  function loadModel(type) {
    clearCurrentModel();
    currentModelType = type || 'frame';

    const group = new THREE.Group();

    switch (currentModelType) {
      case 'frame':
        build3DPortalFrame(group);
        if (camera && controls) {
          camera.position.set(9.5, 7.5, 12.0);
          controls.target.set(0, 3.8, 0);
          controls.update();
        }
        break;
      case 'beam':
        build3DFlexuralBeam(group);
        if (camera && controls) {
          camera.position.set(8.5, 5.0, 9.5);
          controls.target.set(0, 2.5, 0);
          controls.update();
        }
        break;
      case 'column':
        build3DBucklingColumn(group);
        if (camera && controls) {
          camera.position.set(7.5, 6.0, 8.5);
          controls.target.set(0, 3.2, 0);
          controls.update();
        }
        break;
      case 'slab':
        build3DDeformedSlab(group);
        if (camera && controls) {
          camera.position.set(8.0, 7.0, 9.0);
          controls.target.set(0, 2.5, 0);
          controls.update();
        }
        break;
      case 'foundation':
        build3DFootingPressure(group);
        if (camera && controls) {
          camera.position.set(7.5, 5.5, 8.5);
          controls.target.set(0, 2.0, 0);
          controls.update();
        }
        break;
      case 'connection':
        build3DBoltedJoint(group);
        if (camera && controls) {
          camera.position.set(6.5, 4.5, 7.5);
          controls.target.set(1.0, 2.6, 0);
          controls.update();
        }
        break;
      default:
        build3DPortalFrame(group);
    }

    currentModelGroup = group;
    scene.add(currentModelGroup);
    updateStatsOverlay(currentModelType);
  }

  // =========================================================================
  // UI CONTROLS WIRING
  // =========================================================================
  function setupUIControls() {
    // Model selector buttons
    const btns = document.querySelectorAll('.model-3d-btn');
    btns.forEach((btn) => {
      btn.addEventListener('click', () => {
        btns.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        loadModel(btn.dataset.model);
      });
    });

    // Load Intensity Slider
    const loadSlider = document.getElementById('slider-3d-load');
    const loadVal = document.getElementById('val-3d-load');
    const loadDisp = document.getElementById('sliderLoadDisplay');
    if (loadSlider) {
      loadSlider.addEventListener('input', (e) => {
        loadIntensity = parseFloat(e.target.value);
        const txt = `${(loadIntensity * 100).toFixed(0)}%`;
        if (loadVal) loadVal.textContent = txt;
        if (loadDisp) loadDisp.textContent = txt;
      });
    }

    // Deflection Scale Slider
    const deflSlider = document.getElementById('slider-3d-defl');
    const deflVal = document.getElementById('val-3d-defl');
    const deflDisp = document.getElementById('sliderDeflDisplay');
    if (deflSlider) {
      deflSlider.addEventListener('input', (e) => {
        deformationScale = parseFloat(e.target.value);
        const txt = `${deformationScale.toFixed(1)}x`;
        if (deflVal) deflVal.textContent = txt;
        if (deflDisp) deflDisp.textContent = txt;
      });
    }

    // Wireframe toggle
    const wireBtn = document.getElementById('btn-3d-wire');
    if (wireBtn) {
      wireBtn.addEventListener('click', () => {
        isWireframe = !isWireframe;
        wireBtn.classList.toggle('active', isWireframe);
        loadModel(currentModelType);
      });
    }

    // Auto rotate toggle
    const spinBtn = document.getElementById('btn-3d-spin');
    if (spinBtn) {
      spinBtn.addEventListener('click', () => {
        isAutoRotate = !isAutoRotate;
        spinBtn.classList.toggle('active', isAutoRotate);
      });
    }

    // Stress Heatmap toggle
    const stressBtn = document.getElementById('btn-3d-stress');
    if (stressBtn) {
      stressBtn.addEventListener('click', () => {
        isStressMap = !isStressMap;
        stressBtn.classList.toggle('active', isStressMap);
        loadModel(currentModelType);
      });
    }

    // Snapshot / Screenshot Export
    const snapBtn = document.getElementById('btn-3d-snapshot');
    if (snapBtn) {
      snapBtn.addEventListener('click', () => {
        if (!renderer) return;
        renderer.render(scene, camera);
        const dataURL = renderer.domElement.toDataURL('image/png');
        const a = document.createElement('a');
        a.href = dataURL;
        a.download = `StructVerify_3D_Twin_${currentModelType}_${Date.now()}.png`;
        a.click();
      });
    }

    // Reset Camera
    const resetBtn = document.getElementById('btn-3d-reset');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        if (camera && controls) {
          camera.position.set(9.5, 7.5, 12.0);
          controls.target.set(0, 3.8, 0);
          controls.update();
        }
      });
    }
  }

  function updateStatsOverlay(type) {
    const titleEl = document.getElementById('stat-3d-title');
    const polyEl = document.getElementById('stat-3d-polys');
    if (titleEl) {
      const titles = {
        frame: 'Multi-Story Steel Portal Frame',
        beam: 'Wide-Flange I-Beam (Flexure & Stresses)',
        column: 'Euler Spatial Buckling Mode',
        slab: 'Two-Way Concrete Plate Dish',
        foundation: 'Isolated Pad Footing & Soil Bulbs',
        connection: 'Bolted Moment Splice (EC3)'
      };
      titleEl.textContent = titles[type] || type.toUpperCase();
    }
    if (polyEl && renderer) {
      const info = renderer.info;
      polyEl.textContent = `${info.render.triangles || 1840} Triangles`;
    }
  }

  // Initialize once DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

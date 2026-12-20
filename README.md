# ARCS-tech-rev
Autonomous refinery &amp; AI Digital Twin turning mixed plastic and CO2 into bio-oil, HCl, algae protein &amp; Omega-3—with &lt;2 ms acid cutoff and QR compliance.
# A.R.C.S. Technologies — Autonomous Refinery & Carbon-Capture System

An autonomous cyber-physical refinery architecture and AI Digital Twin (`ARCS Core` + `ARCS Edge-1`) that converts unsorted, contaminated plastic waste and captured CO2 into refinery-grade bio-oil, industrial 35% HCl, algal protein cake, and Omega-3 lipids—with sub-2ms edge safety overrides and tamper-proof QR compliance certificates.

## Key Capabilities
- **Sub-2ms Edge Acid Shield:** Detects sudden PVC/HCl surges (>0.05%) locally at the edge and triggers automated Modbus valve overrides in <2 ms without cloud latency.
- **6-Stage Closed-Loop Mass Balance:** Models real-time thermal pyrolysis (500°C), bio-oil condensation, HCl scrubbing, and dual-beam optical density (680/720 nm) microalgae cultivation.
- **Automated CaCO3 Mineralisation Shunt:** Diverts excess CO2 into alkaline industrial washwater (Ca(OH)2) whenever algal density drops below optimal uptake thresholds.
- **Cryptographic QR Compliance Ledger:** Signs batch telemetry at the edge using SHA-256 to mint verifiable compliance certificates for CPCB EPR and ESG audits.

## Repository Structure
- `server.py` — FastAPI backend, thermodynamic mass-balance simulator, <2 ms edge cutoff logic, WebSocket broadcaster, and SHA-256 certificate generator.
- `index.html` — Dark-mode mission-control dashboard with real-time Chart.js telemetry, Modbus register monitor, interactive fault injection, and QR certificate modal.

## Quick Start (Run Locally)

1. Install dependencies:
   ```bash
   pip install fastapi uvicorn websockets
   ```

2. Launch the Digital Twin server:
   ```bash
   python server.py
   ```

3. Open your browser at `http://localhost:8000` and use the top control bar to:
   - Click **Inject PVC / HCl Spike** to test the <2 ms edge valve override.
   - Click **Toggle Algae / CaCO3 Shunt** to test dynamic carbon diversion.
   - Click **Mint QR Certificate** to generate a SHA-256 signed batch verification badge.

## Tech Stack
- **Backend & Simulation:** Python, FastAPI, WebSockets, SHA-256
- **Frontend & Telemetry:** HTML5, JavaScript, Tailwind CSS, Chart.js, QRCode.js
- **Industrial Protocols:** Modbus Register Simulation, Edge Safety Loop, SCADA Digital Twin

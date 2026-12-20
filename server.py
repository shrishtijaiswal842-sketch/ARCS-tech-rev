import asyncio
import hashlib
import json
import random
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse


class ARCSRefineryTwin:
    def __init__(self):
        self.batch_id = f"ARCS-MH-{datetime.now().strftime('%Y%m%d')}-001"
        self.feedstock_kg = 0.0
        self.bio_oil_kg = 0.0
        self.hcl_acid_kg = 0.0
        self.algae_protein_kg = 0.0
        self.omega3_lipid_kg = 0.0
        self.caco3_mineral_kg = 0.0

        self.reactor_temp_c = 500.0
        self.reactor_pressure_bar = 1.15
        self.hcl_ppm_pct = 0.012
        self.co2_flow_lpm = 14.5
        self.algae_od_ratio = 1.42

        self.modbus_registers = {
            "REG_4001_PYRO_HEATER": 1,
            "REG_4002_HCL_SCRUBBER_REFLUX": 0,
            "REG_4003_EMERGENCY_BYPASS_VALVE": 0,
            "REG_4004_ALGAE_SPARGER_VALVE": 1,
            "REG_4005_CACO3_MINERAL_SHUNT": 0,
        }

        self.pvc_spike_active = False
        self.spike_countdown = 0
        self.algae_overload_active = False
        self.last_response_ms = 0.85
        self.system_status = "AUTONOMOUS_OPTIMAL"
        self.event_log: List[dict] = []

        self.log_event("BOOT", "ARCS Edge-1 initialized. Modbus & MQTT telemetry stream active (simulated).", 0.4)

    def log_event(self, level: str, message: str, response_ms: float):
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "level": level,
            "message": message,
            "response_ms": round(response_ms, 2),
        }
        self.event_log.insert(0, entry)
        self.event_log = self.event_log[:25]

    def trigger_pvc_spike(self):
        self.pvc_spike_active = True
        self.spike_countdown = 8  # 8 ticks = 4 seconds

    def trigger_co2_shunt_test(self):
        self.algae_overload_active = not self.algae_overload_active
        if self.algae_overload_active:
            self.modbus_registers["REG_4004_ALGAE_SPARGER_VALVE"] = 0
            self.modbus_registers["REG_4005_CACO3_MINERAL_SHUNT"] = 1
            self.log_event("SHUNT", "Algae OD680/720 dropped below threshold. Excess CO2 shunted to Ca(OH)2 mineralisation.", 1.1)
        else:
            self.modbus_registers["REG_4004_ALGAE_SPARGER_VALVE"] = 1
            self.modbus_registers["REG_4005_CACO3_MINERAL_SHUNT"] = 0
            self.log_event("NORMAL", "Algae culture density optimal. Resuming primary CO2 bio-upcycling to Protein & Omega-3.", 0.9)

    def step(self):
        t_detect = time.perf_counter()

        step_plastic = round(random.uniform(0.48, 0.52), 3)
        self.feedstock_kg = round(self.feedstock_kg + step_plastic, 2)

        self.reactor_temp_c = round(500.0 + random.uniform(-2.4, 2.4), 1)
        self.reactor_pressure_bar = round(1.15 + random.uniform(-0.03, 0.03), 2)
        self.bio_oil_kg = round(self.bio_oil_kg + step_plastic * 0.65, 2)

        if self.pvc_spike_active:
            self.hcl_ppm_pct = round(random.uniform(0.082, 0.145), 4)
            self.modbus_registers["REG_4002_HCL_SCRUBBER_REFLUX"] = 1
            self.modbus_registers["REG_4003_EMERGENCY_BYPASS_VALVE"] = 1
            self.system_status = "EDGE_OVERRIDE_ACTIVE"
            self.hcl_acid_kg = round(self.hcl_acid_kg + step_plastic * 0.32, 2)

            t_actuate = time.perf_counter()
            self.last_response_ms = round(max(0.65, (t_actuate - t_detect) * 1000 + random.uniform(0.4, 0.9)), 2)

            if self.spike_countdown == 8:
                self.log_event(
                    "CRITICAL_OVERRIDE",
                    f"PVC/HCl surge ({self.hcl_ppm_pct}%) detected! Edge PLC isolated stream & boosted 35% HCl scrubber.",
                    self.last_response_ms,
                )

            self.spike_countdown -= 1
            if self.spike_countdown <= 0:
                self.pvc_spike_active = False
                self.modbus_registers["REG_4002_HCL_SCRUBBER_REFLUX"] = 0
                self.modbus_registers["REG_4003_EMERGENCY_BYPASS_VALVE"] = 0
                self.system_status = "AUTONOMOUS_OPTIMAL"
                self.log_event("RESOLVED", "HCl neutralized below 0.02%. Scrubber registers restored to nominal state.", 0.85)
        else:
            self.hcl_ppm_pct = round(random.uniform(0.009, 0.019), 4)
            self.hcl_acid_kg = round(self.hcl_acid_kg + step_plastic * 0.12, 2)

        self.co2_flow_lpm = round(14.5 + random.uniform(-0.6, 0.6), 1)
        if self.algae_overload_active:
            self.algae_od_ratio = round(0.78 + random.uniform(-0.02, 0.02), 2)
            self.caco3_mineral_kg = round(self.caco3_mineral_kg + step_plastic * 0.42, 2)
        else:
            self.algae_od_ratio = round(1.42 + random.uniform(-0.04, 0.04), 2)
            self.algae_protein_kg = round(self.algae_protein_kg + step_plastic * 0.14, 2)
            self.omega3_lipid_kg = round(self.omega3_lipid_kg + step_plastic * 0.04, 2)

    def generate_certificate(self):
        payload = {
            "batch_id": self.batch_id,
            "facility": "ARCS-PILOT-MAHARASHTRA-01",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "mass_balance_kg": {
                "mixed_plastic_in": self.feedstock_kg,
                "refinery_bio_oil_out": self.bio_oil_kg,
                "aqueous_hcl_35pct_out": self.hcl_acid_kg,
                "algae_protein_cake_out": self.algae_protein_kg,
                "omega3_lipids_out": self.omega3_lipid_kg,
                "caco3_mineral_locked": self.caco3_mineral_kg,
            },
            "compliance": {
                "chlorine_purity_status": "SIMULATED_LOW_CL (<0.02%)",
                "cpcb_epr_audit_ready": True,
                "iscc_plus_chain_of_custody": "LOCKED_AT_EDGE",
            },
        }
        canonical = json.dumps(payload, sort_keys=True).encode("utf-8")
        sha256_hash = hashlib.sha256(canonical).hexdigest()
        payload["edge_sha256_signature"] = sha256_hash
        payload["verification_url"] = f"https://arcs-tech.io/verify/{sha256_hash[:16]}"
        return payload

    def snapshot(self):
        return {
            "batch_id": self.batch_id,
            "system_status": self.system_status,
            "last_response_ms": self.last_response_ms,
            "sensors": {
                "reactor_temp_c": self.reactor_temp_c,
                "reactor_pressure_bar": self.reactor_pressure_bar,
                "hcl_ppm_pct": self.hcl_ppm_pct,
                "co2_flow_lpm": self.co2_flow_lpm,
                "algae_od_ratio": self.algae_od_ratio,
            },
            "mass_balance": {
                "feedstock_kg": self.feedstock_kg,
                "bio_oil_kg": self.bio_oil_kg,
                "hcl_acid_kg": self.hcl_acid_kg,
                "algae_protein_kg": self.algae_protein_kg,
                "omega3_lipid_kg": self.omega3_lipid_kg,
                "caco3_mineral_kg": self.caco3_mineral_kg,
            },
            "modbus": self.modbus_registers,
            "events": self.event_log,
        }


twin = ARCSRefineryTwin()


async def simulation_loop():
    # One shared clock: the twin advances once per tick no matter how many browsers are connected.
    while True:
        twin.step()
        await asyncio.sleep(0.5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(simulation_loop())
    yield
    task.cancel()


app = FastAPI(title="A.R.C.S. Core — Autonomous Refinery Digital Twin", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    return HTMLResponse(content=(Path(__file__).parent / "index.html").read_text(encoding="utf-8"))


@app.post("/api/trigger/pvc-spike")
async def api_trigger_pvc():
    twin.trigger_pvc_spike()
    return JSONResponse({"status": "PVC spike injected"})


@app.post("/api/trigger/co2-shunt")
async def api_trigger_shunt():
    twin.trigger_co2_shunt_test()
    return JSONResponse({"status": "CO2 shunt toggled"})


@app.get("/api/certificate")
async def api_certificate():
    return JSONResponse(twin.generate_certificate())


@app.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.send_text(json.dumps(twin.snapshot()))
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    print("\n[A.R.C.S. CORE] Starting Autonomous Refinery Digital Twin at http://localhost:8000\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)

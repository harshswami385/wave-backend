from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .calculations import compute_wave_outputs
from .models import WaveInput, WaveOutput


app = FastAPI(title="WaveLab API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/calculate", response_model=WaveOutput)
def calculate(payload: WaveInput) -> WaveOutput:
    try:
        return compute_wave_outputs(
            wave_period=payload.wave_period,
            h0=payload.deep_water_wave_height,
            depth=payload.water_depth,
            bed_slope=payload.bed_slope,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

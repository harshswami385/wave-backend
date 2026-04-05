from pydantic import BaseModel, Field


class WaveInput(BaseModel):
    wave_period: float = Field(..., gt=0, description="Wave period T in seconds")
    deep_water_wave_height: float = Field(..., gt=0, description="Deep water wave height H0 in meters")
    water_depth: float = Field(..., gt=0, description="Water depth d in meters")
    bed_slope: float = Field(..., gt=0, description="Bed slope tan(beta)")


class SeriesPoint(BaseModel):
    depth: float
    wavelength: float
    celerity: float
    wave_height: float


class WaveOutput(BaseModel):
    L0: float
    L: float
    C: float
    wave_type: str
    Hb: float
    hb: float
    iribarren_number: float
    breaker_type: str
    energy_dissipation_zone: str
    breaking_ratio_h0_l0: float
    chart_data: list[SeriesPoint]

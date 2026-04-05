import math
from typing import List

from .models import SeriesPoint, WaveOutput


G = 9.81
PI = math.pi


def deep_water_wavelength(wave_period: float) -> float:
    # Deep-water approximation: L0 = 1.56 * T^2
    return 1.56 * wave_period**2


def solve_dispersion_wavelength(wave_period: float, depth: float, tol: float = 1e-6, max_iter: int = 200) -> float:
    # Iteratively solve: L = (gT^2 / 2pi) * tanh(2pid / L)
    lhs = (G * wave_period**2) / (2 * PI)
    wavelength = max(lhs, 1e-6)

    for _ in range(max_iter):
        next_wavelength = lhs * math.tanh((2 * PI * depth) / max(wavelength, 1e-9))
        if abs(next_wavelength - wavelength) < tol:
            return max(next_wavelength, 1e-6)
        wavelength = max(next_wavelength, 1e-6)

    return max(wavelength, 1e-6)


def classify_wave(depth: float, wavelength: float) -> str:
    ratio = depth / max(wavelength, 1e-9)
    if ratio > 0.5:
        return "Deep Water"
    if ratio < 0.05:
        return "Shallow Water"
    return "Intermediate Water"


def munk_breaking_height(h0: float, l0: float) -> float:
    # Munk (1949): Hb/H0 = 1 / (3.3 * (H0/L0)^(1/3))
    hb_ratio = 1 / (3.3 * (h0 / max(l0, 1e-9)) ** (1 / 3))
    return h0 * hb_ratio


def iribarren_number(bed_slope: float, h0: float, l0: float) -> float:
    return bed_slope / math.sqrt(h0 / max(l0, 1e-9))


def breaker_type(xi: float) -> str:
    if xi < 0.5:
        return "Spilling"
    if xi <= 3.3:
        return "Plunging"
    if xi <= 5:
        return "Surging"
    return "Collapsing"


def energy_zone_text(breaker: str) -> str:
    mapping = {
        "Spilling": "Wide surf zone with gradual, distributed energy dissipation.",
        "Plunging": "Concentrated dissipation near plunge point; energetic impact region.",
        "Surging": "Narrow breaker zone with reduced turbulent dissipation offshore.",
        "Collapsing": "Rapid nearshore collapse with highly localized dissipation.",
    }
    return mapping.get(breaker, "Nearshore dissipation zone estimated from breaker regime.")


def group_velocity_ratio(depth: float, wavelength: float) -> float:
    kd = (2 * PI * depth) / max(wavelength, 1e-9)
    if kd < 1e-9:
        return 1.0
    return 0.5 * (1 + (2 * kd) / math.sinh(2 * kd))


def build_chart_series(wave_period: float, h0: float, offshore_depth: float, bed_slope: float) -> List[SeriesPoint]:
    points: List[SeriesPoint] = []
    steps = 40
    shore_distance = offshore_depth / max(bed_slope, 1e-9)
    cg0 = G * wave_period / (4 * PI)

    for i in range(steps + 1):
        x = shore_distance * i / steps
        depth = max(offshore_depth - bed_slope * x, 0.25)
        wavelength = solve_dispersion_wavelength(wave_period, depth)
        celerity = wavelength / wave_period
        cg = group_velocity_ratio(depth, wavelength) * celerity

        # Energy-conserving shoaling with a breaking cap.
        shoaled_height = h0 * math.sqrt(cg0 / max(cg, 1e-9))
        wave_height = min(shoaled_height, 0.78 * depth)
        points.append(
            SeriesPoint(
                depth=round(depth, 4),
                wavelength=round(wavelength, 4),
                celerity=round(celerity, 4),
                wave_height=round(wave_height, 4),
            )
        )

    return points


def compute_wave_outputs(wave_period: float, h0: float, depth: float, bed_slope: float) -> WaveOutput:
    l0 = deep_water_wavelength(wave_period)
    l = solve_dispersion_wavelength(wave_period, depth)
    c = l / wave_period
    wave_type = classify_wave(depth, l)

    hb = munk_breaking_height(h0, l0)
    h_break_depth = hb / 0.78

    xi = iribarren_number(bed_slope, h0, l0)
    breaker = breaker_type(xi)
    zone = energy_zone_text(breaker)

    chart_data = build_chart_series(wave_period, h0, depth, bed_slope)

    hb_h0_ratio = hb / h0

    return WaveOutput(
        L0=round(l0, 4),
        L=round(l, 4),
        C=round(c, 4),
        wave_type=wave_type,
        Hb=round(hb, 4),
        hb=round(h_break_depth, 4),
        iribarren_number=round(xi, 4),
        breaker_type=breaker,
        energy_dissipation_zone=zone,
        breaking_ratio_h0_l0=round(hb_h0_ratio, 4),
        chart_data=chart_data,
    )

"""Convert farm context into the structured context block used in prompts."""
from .schemas import FarmContext


def render_context(ctx: FarmContext) -> str:
    parts = [f"Crop: {ctx.crop}", f"State: {ctx.state}"]
    if ctx.soil_type:
        parts.append(f"Soil type: {ctx.soil_type}")
    if ctx.growth_stage:
        parts.append(f"Growth stage: {ctx.growth_stage}")
    if ctx.weather:
        parts.append(f"Weather: {ctx.weather}")
    if ctx.irrigation:
        parts.append(f"Irrigation: {ctx.irrigation}")
    return "\n".join(parts)


def missing_fields(ctx: FarmContext) -> list:
    missing = []
    if not ctx.soil_type:
        missing.append("soil type")
    if not ctx.growth_stage:
        missing.append("growth stage")
    return missing

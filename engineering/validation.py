"""Input validation and typed schema definitions for StructVerify AI."""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class ExtractedClaim(BaseModel):
    quantity: str
    value: float
    unit: str
    original_text: str = ""


class BeamSpecification(BaseModel):
    beam_type: Literal["simply_supported", "cantilever"]
    load_type: Literal["full_span_udl", "central_point_load", "free_end_point_load"]
    span_m: float = Field(gt=0.0, description="Beam span in meters, must be positive")
    load_magnitude: float = Field(gt=0.0, description="Load magnitude in kN or kN/m")
    load_unit: str = Field(default="kN/m")

    @field_validator("span_m")
    def span_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Span must be strictly greater than 0")
        return v


class ColumnSpecification(BaseModel):
    end_condition: Literal["fixed_fixed", "fixed_pinned", "pinned_pinned", "fixed_free"]
    length_m: float = Field(gt=0.0)
    radius_gyration_mm: float = Field(gt=0.0)
    elastic_modulus_gpa: float = Field(default=200.0, gt=0.0)
    inertia_mm4: Optional[float] = None


class SlabSpecification(BaseModel):
    short_span_m: float = Field(gt=0.0)
    long_span_m: float = Field(gt=0.0)
    load_kpa: float = Field(gt=0.0)


class FrameSpecification(BaseModel):
    story_height_m: float = Field(gt=0.0)
    bay_width_m: float = Field(gt=0.0)
    lateral_force_kn: float = Field(gt=0.0)


class FoundationSpecification(BaseModel):
    width_m: float = Field(gt=0.0)
    axial_load_kn: float = Field(gt=0.0)
    ultimate_bearing_kpa: float = Field(gt=0.0)


class ConnectionSpecification(BaseModel):
    bolt_diameter_mm: int = Field(gt=0)
    steel_grade: str = "8.8"
    number_of_bolts: int = Field(default=4, ge=1)


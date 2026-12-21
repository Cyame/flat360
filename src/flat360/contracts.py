"""The versioned wire format for structural shot validation."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Index = Annotated[int, Field(ge=0, le=2**53 - 1)]
Positive = Annotated[int, Field(gt=0, le=2**53 - 1)]
Identifier = Annotated[str, Field(min_length=1, pattern=r"\S")]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False, frozen=True)


class Span(Model):
    start: Index
    endExclusive: Positive

    @model_validator(mode="after")
    def nonempty(self) -> Self:
        if self.endExclusive <= self.start:
            raise ValueError("endExclusive must be greater than start")
        return self


class FrameRange(Span):
    unit: Literal["frame"]


class TimeBase(Model):
    numerator: Positive
    denominator: Positive


class TimeRange(Span):
    unit: Literal["tick"]
    timeBase: TimeBase


class Pose(Model):
    yaw: float
    pitch: Annotated[float, Field(ge=-90, le=90)]
    roll: float
    hfov: Annotated[float, Field(gt=0, lt=180)]


class ShotRequest(Model):
    contractVersion: Literal["1"]
    shotId: Identifier
    assetId: Identifier
    source: FrameRange | TimeRange
    camera: Pose


class ShotResult(Model):
    contractVersion: Literal["1"]
    shotId: Identifier
    source: FrameRange | TimeRange
    length: Positive


class ErrorResult(Model):
    contractVersion: Literal["1"]
    code: Literal["invalid_request", "io_error", "probe_failed", "missing_tool"]
    message: str


def validate_shot(request: ShotRequest) -> ShotResult:
    """Return source units, never an inferred composition frame count."""
    span = request.source
    return ShotResult(
        contractVersion="1",
        shotId=request.shotId,
        source=span,
        length=span.endExclusive - span.start,
    )

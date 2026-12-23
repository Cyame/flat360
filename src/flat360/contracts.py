# SPDX-FileCopyrightText: 2026 Marlon Xu
# SPDX-License-Identifier: LGPL-3.0-only

"""The versioned wire format for structural shot validation."""

from fractions import Fraction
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

    def seconds(self) -> tuple[Fraction, Fraction]:
        """Exact source offsets from the first visible video frame after edits."""
        base = Fraction(self.timeBase.numerator, self.timeBase.denominator)
        return self.start * base, self.endExclusive * base

    def overlap(self, start: Fraction, end: Fraction) -> Fraction:
        """Visible duration of a display interval in the same relative seconds."""
        left, right = self.seconds()
        return max(Fraction(0), min(end, right) - max(start, left))


class Pose(Model):
    yaw: Annotated[float, Field(ge=-180, lt=180)]
    pitch: Annotated[float, Field(ge=-90, le=90)]
    roll: Annotated[float, Field(ge=-180, lt=180)]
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


ErrorCode = Literal[
    "invalid_request",
    "io_error",
    "probe_failed",
    "missing_tool",
    "invalid_usage",
    "internal_error",
]


class ErrorResult(Model):
    errorVersion: Literal["1"]
    origin: Literal["flat360"]
    code: ErrorCode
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

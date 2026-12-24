from __future__ import annotations

import base64
import io
import json
from typing import Any

import numpy as np
from PIL import Image

SYSTEM = "You measure camera angles from product photos and answer in the JSON format asked for."
QUESTION = (
    "The photo shows one object standing on the ground. Estimate the elevation of the camera: the angle in degrees between the line of sight "
    "and the horizontal ground plane. 0 = the camera is level with the object, top faces look like thin lines; 90 = straight down; negative = "
    "the camera looks up and undersides show.\n"
    "Measure, do not guess by habit: a round horizontal rim, disc or plate looks like an ellipse, and its height divided by its width is the sine "
    "of the angle; the top of a box looks shorter than its real depth by the same factor; when the near and the far edge of a horizontal face "
    "almost coincide, the angle is a few degrees. Name up to three such measurements with the numbers you read off the photo, then give the angle "
    "and the range you are sure of.")
SIDE = 768
THIN, LOW, TALL = 0.25, 0.5, 0.65
LEANS = {"low": (15, 22, 30, 38), "mid": (8, 15, 22), "tall": (0, 8, 15)}
SHIFT = {"low": 0, "mid": -8, "tall": -8}


def content(photo: bytes) -> list[dict[str, Any]]:
    picture = Image.open(io.BytesIO(photo)).convert("RGB")
    picture.thumbnail((SIDE, SIDE))
    buffer = io.BytesIO()
    picture.save(buffer, "PNG")
    url = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    return [{"type": "input_text", "text": QUESTION}, {"type": "input_image", "image_url": url, "detail": "high"}]


def form() -> dict[str, Any]:
    return {"format": {"type": "json_schema", "name": "camera", "strict": True, "schema": {
        "type": "object", "additionalProperties": False, "required": ["measurements", "elevation", "least", "most", "top"],
        "properties": {"measurements": {"type": "array", "items": {"type": "string"}}, "elevation": {"type": "number"},
                       "least": {"type": "number"}, "most": {"type": "number"},
                       "top": {"type": "string", "enum": ["hidden", "sliver", "clear", "wide"]}}}}}


def elevation(answer: str) -> float | None:
    try:
        angle = float(json.loads(answer)["elevation"])
    except (ValueError, TypeError, KeyError):
        return None
    return angle if -90 <= angle <= 90 else None


def kind(sheet: bytes) -> str | None:
    pair = np.asarray(Image.open(io.BytesIO(sheet)).convert("RGB"))
    half = pair.shape[1] // 2
    heights, widths = [], []
    for tile in (pair[:, :half], pair[:, half:]):
        ys, xs = np.nonzero((tile < 245).any(-1))
        if ys.size == 0:
            return None
        heights.append(int(ys.max() - ys.min() + 1))
        widths.append(int(xs.max() - xs.min() + 1))
    if min(widths) < THIN * max(widths):
        return None
    ratio = max(heights) / max(widths)
    return "tall" if ratio >= TALL else "low" if ratio < LOW else "mid"


def lean(shape: str, above: float) -> int:
    goal = above + SHIFT[shape]
    return min(LEANS[shape], key=lambda angle: (abs(angle - goal), angle))

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CameraPose:
    yaw: float
    pitch: float
    zoom: float
    pan_x: float
    pan_y: float
    field_of_view: float

    @classmethod
    def interpolate(cls, first: "CameraPose", second: "CameraPose", amount: float) -> "CameraPose":
        amount = max(0.0, min(1.0, float(amount)))

        def blend(start: float, end: float) -> float:
            return start + (end - start) * amount

        # Take the shortest route around the orbit instead of spinning the long way.
        yaw_delta = (second.yaw - first.yaw + 180.0) % 360.0 - 180.0
        return cls(
            yaw=first.yaw + yaw_delta * amount,
            pitch=blend(first.pitch, second.pitch),
            zoom=blend(first.zoom, second.zoom),
            pan_x=blend(first.pan_x, second.pan_x),
            pan_y=blend(first.pan_y, second.pan_y),
            field_of_view=blend(first.field_of_view, second.field_of_view),
        )


class CameraAnimation:
    """Ordered camera poses with interpolated lookup between keyed frames."""

    def __init__(self) -> None:
        self._keyframes: dict[int, CameraPose] = {}

    @property
    def frames(self) -> tuple[int, ...]:
        return tuple(sorted(self._keyframes))

    def __len__(self) -> int:
        return len(self._keyframes)

    def set_keyframe(self, frame: int, pose: CameraPose) -> None:
        if frame < 1:
            raise ValueError("Camera keyframe numbers start at 1")
        self._keyframes[int(frame)] = pose

    def remove_keyframe(self, frame: int) -> bool:
        return self._keyframes.pop(int(frame), None) is not None

    def has_keyframe(self, frame: int) -> bool:
        return int(frame) in self._keyframes

    def pose_at(self, frame: int | float) -> CameraPose | None:
        frames = self.frames
        if not frames:
            return None
        position = float(frame)
        if position <= frames[0]:
            return self._keyframes[frames[0]]
        if position >= frames[-1]:
            return self._keyframes[frames[-1]]
        right_index = bisect_right(frames, position)
        left_frame, right_frame = frames[right_index - 1], frames[right_index]
        amount = (position - left_frame) / (right_frame - left_frame)
        return CameraPose.interpolate(self._keyframes[left_frame], self._keyframes[right_frame], amount)

    def previous_frame(self, frame: int) -> int | None:
        frames = self.frames
        index = bisect_left(frames, int(frame)) - 1
        return frames[index] if index >= 0 else None

    def next_frame(self, frame: int) -> int | None:
        frames = self.frames
        index = bisect_right(frames, int(frame))
        return frames[index] if index < len(frames) else None

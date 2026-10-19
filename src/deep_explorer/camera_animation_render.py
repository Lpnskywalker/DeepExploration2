from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from queue import Empty, Queue
import re
from threading import Event, Thread
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable, TYPE_CHECKING

from .camera_animation import CameraAnimation
from .raytracer import CameraSettings, LightingSettings, RayTraceSettings, RayTracer
from .theme import COLORS

if TYPE_CHECKING:
    from .opengl_viewport import MeshRenderData, Viewport3D


@dataclass(frozen=True, slots=True)
class CameraSequenceSettings:
    start_frame: int
    end_frame: int
    frame_step: int = 1
    width: int = 640
    height: int = 480
    samples: int = 2
    max_bounces: int = 1
    exposure: float = 1.0
    ground: bool = True
    prefix: str = "frame_"
    overwrite: bool = False

    @property
    def frames(self) -> tuple[int, ...]:
        if self.start_frame < 1:
            raise ValueError("The start frame must be at least 1")
        if self.end_frame < self.start_frame:
            raise ValueError("The end frame must be at or after the start frame")
        if self.frame_step < 1:
            raise ValueError("The frame step must be at least 1")
        if self.width < 32 or self.height < 32:
            raise ValueError("The render resolution must be at least 32 × 32")
        if self.samples < 1:
            raise ValueError("Samples must be at least 1")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", self.prefix):
            raise ValueError("The filename prefix may contain only letters, numbers, underscores, and hyphens")
        return tuple(range(self.start_frame, self.end_frame + 1, self.frame_step))


def render_camera_sequence(
    animation: CameraAnimation,
    render_data: list[MeshRenderData],
    lighting: LightingSettings,
    settings: CameraSequenceSettings,
    output_directory: Path,
    cancel: Event | None = None,
    progress: Callable[[int, float, Path], None] | None = None,
    tracer_factory: Callable[[list[MeshRenderData]], RayTracer] = RayTracer,
) -> list[Path]:
    if not len(animation):
        raise ValueError("Add at least one camera keyframe before rendering an image sequence")
    frames = settings.frames
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)
    padding = max(4, len(str(settings.end_frame)))
    targets = [output_directory / f"{settings.prefix}{frame:0{padding}d}.png" for frame in frames]
    if not settings.overwrite:
        existing = next((path for path in targets if path.exists()), None)
        if existing is not None:
            raise FileExistsError(f"{existing.name} already exists; enable overwrite or choose another folder")

    tracer = tracer_factory(render_data)
    render_settings = RayTraceSettings(
        width=settings.width,
        height=settings.height,
        samples=settings.samples,
        max_bounces=settings.max_bounces,
        exposure=settings.exposure,
        ground=settings.ground,
    )
    outputs: list[Path] = []
    total = len(frames)
    for index, (frame, target) in enumerate(zip(frames, targets)):
        if cancel is not None and cancel.is_set():
            break
        pose = animation.pose_at(frame)
        assert pose is not None
        camera = CameraSettings(
            yaw=pose.yaw,
            pitch=pose.pitch,
            zoom=pose.zoom,
            pan_x=pose.pan_x,
            pan_y=pose.pan_y,
            field_of_view=pose.field_of_view,
        )

        def frame_progress(_image: object, fraction: float) -> None:
            if progress is not None:
                progress(frame, (index + fraction) / total, target)

        image = tracer.render(camera, lighting, render_settings, cancel, frame_progress)
        if cancel is not None and cancel.is_set():
            break
        temporary = target.with_name(f".{target.name}.{os.getpid()}.tmp")
        try:
            image.save(temporary, format="PNG")
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
        outputs.append(target)
        if progress is not None:
            progress(frame, (index + 1) / total, target)
    return outputs


class CameraSequenceRenderDialog(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Misc,
        animation: CameraAnimation,
        render_data: list[MeshRenderData],
        viewport: Viewport3D,
        timeline_end: int,
    ) -> None:
        super().__init__(parent)
        self.title("Render Camera Animation")
        self.geometry("560x510")
        self.resizable(False, False)
        self.configure(background=COLORS["window"])
        self.transient(parent)
        self.animation = animation
        self.render_data = render_data
        self.lighting = LightingSettings(
            azimuth=viewport.light_azimuth,
            elevation=viewport.light_elevation,
            intensity=max(0.1, viewport.light_intensity * 3.0),
            ambient=viewport.ambient_strength,
            color=viewport.light_color,
        )
        keyed_frames = animation.frames
        self.start_var = tk.IntVar(value=keyed_frames[0] if keyed_frames else 1)
        self.end_var = tk.IntVar(value=keyed_frames[-1] if keyed_frames else max(1, timeline_end))
        self.step_var = tk.IntVar(value=1)
        self.resolution_var = tk.StringVar(value="640 × 480")
        self.samples_var = tk.IntVar(value=2)
        self.reflections_var = tk.BooleanVar(value=True)
        self.ground_var = tk.BooleanVar(value=True)
        self.exposure_var = tk.DoubleVar(value=1.0)
        self.prefix_var = tk.StringVar(value="frame_")
        self.overwrite_var = tk.BooleanVar(value=False)
        self.folder_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Choose an output folder and render range")
        self._cancel = Event()
        self._results: Queue[tuple[str, object]] = Queue()
        self._running = False
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.bind("<Destroy>", self._destroyed, add="+")
        self.after(80, self._poll_results)

    def _build_ui(self) -> None:
        body = ttk.Frame(self, style="Panel.TFrame", padding=14)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="CAMERA IMAGE SEQUENCE", style="Title.TLabel").pack(anchor="w", pady=(0, 12))

        destination = ttk.LabelFrame(body, text="Output", padding=9)
        destination.pack(fill="x")
        folder_row = ttk.Frame(destination, style="Panel.TFrame")
        folder_row.pack(fill="x")
        ttk.Entry(folder_row, textvariable=self.folder_var).pack(side="left", fill="x", expand=True)
        ttk.Button(folder_row, text="Browse…", command=self._choose_folder).pack(side="left", padx=(6, 0))
        prefix_row = ttk.Frame(destination, style="Panel.TFrame")
        prefix_row.pack(fill="x", pady=(7, 0))
        ttk.Label(prefix_row, text="Filename prefix", width=16).pack(side="left")
        ttk.Entry(prefix_row, textvariable=self.prefix_var, width=20).pack(side="left")
        ttk.Label(prefix_row, text="Example: frame_0001.png", style="PanelMuted.TLabel").pack(side="left", padx=8)
        ttk.Checkbutton(destination, text="Overwrite existing frame PNGs", variable=self.overwrite_var).pack(anchor="w", pady=(6, 0))

        options = ttk.LabelFrame(body, text="Frames and quality", padding=9)
        options.pack(fill="x", pady=(12, 0))
        self._number_row(options, 0, "Start frame", self.start_var, 1, 100000)
        self._number_row(options, 1, "End frame", self.end_var, 1, 100000)
        self._number_row(options, 2, "Frame step", self.step_var, 1, 100000)
        ttk.Label(options, text="Resolution").grid(row=0, column=2, sticky="w", padx=(24, 6), pady=4)
        ttk.Combobox(options, textvariable=self.resolution_var,
                     values=("480 × 360", "640 × 480", "800 × 600", "960 × 720", "1280 × 720"),
                     state="readonly", width=13).grid(row=0, column=3, sticky="w", pady=4)
        ttk.Label(options, text="Samples").grid(row=1, column=2, sticky="w", padx=(24, 6), pady=4)
        ttk.Combobox(options, textvariable=self.samples_var, values=(1, 2, 4, 8), state="readonly", width=13).grid(row=1, column=3, sticky="w", pady=4)
        ttk.Label(options, text="Exposure").grid(row=2, column=2, sticky="w", padx=(24, 6), pady=4)
        ttk.Spinbox(options, from_=0.1, to=5.0, increment=0.1, textvariable=self.exposure_var, width=13).grid(row=2, column=3, sticky="w", pady=4)
        ttk.Checkbutton(options, text="Ray-traced reflections", variable=self.reflections_var).grid(row=3, column=0, columnspan=2, sticky="w", pady=(5, 0))
        ttk.Checkbutton(options, text="Ground plane and shadows", variable=self.ground_var).grid(row=3, column=2, columnspan=2, sticky="w", padx=(24, 0), pady=(5, 0))

        self.progress = ttk.Progressbar(body, maximum=100.0)
        self.progress.pack(fill="x", pady=(16, 5))
        ttk.Label(body, textvariable=self.status_var, style="PanelMuted.TLabel").pack(anchor="w")
        buttons = ttk.Frame(body, style="Panel.TFrame")
        buttons.pack(fill="x", side="bottom", pady=(14, 0))
        self.render_button = ttk.Button(buttons, text="Render Frames", style="Accent.TButton", command=self._start_render)
        self.render_button.pack(side="right")
        self.cancel_button = ttk.Button(buttons, text="Close", command=self._close)
        self.cancel_button.pack(side="right", padx=(0, 7))

    @staticmethod
    def _number_row(parent: ttk.Widget, row: int, label: str, variable: tk.IntVar, low: int, high: int) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4)
        ttk.Spinbox(parent, from_=low, to=high, textvariable=variable, width=10).grid(row=row, column=1, sticky="w", padx=(6, 0), pady=4)

    def _choose_folder(self) -> None:
        selected = filedialog.askdirectory(title="Choose animation frame folder", parent=self)
        if selected:
            self.folder_var.set(selected)

    def _settings(self) -> CameraSequenceSettings:
        dimensions = self.resolution_var.get().replace("×", "x").split("x")
        width, height = (int(value.strip()) for value in dimensions)
        return CameraSequenceSettings(
            start_frame=int(self.start_var.get()),
            end_frame=int(self.end_var.get()),
            frame_step=int(self.step_var.get()),
            width=width,
            height=height,
            samples=int(self.samples_var.get()),
            max_bounces=1 if self.reflections_var.get() else 0,
            exposure=float(self.exposure_var.get()),
            ground=self.ground_var.get(),
            prefix=self.prefix_var.get().strip(),
            overwrite=self.overwrite_var.get(),
        )

    def _start_render(self) -> None:
        if self._running:
            return
        folder_text = self.folder_var.get().strip()
        if not folder_text:
            self._choose_folder()
            folder_text = self.folder_var.get().strip()
        if not folder_text:
            return
        try:
            settings = self._settings()
            frame_count = len(settings.frames)
            if not len(self.animation):
                raise ValueError("Add at least one camera keyframe before rendering")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Render Camera Animation", str(exc), parent=self)
            return

        self._running = True
        self._cancel = Event()
        self.render_button.configure(state="disabled")
        self.cancel_button.configure(text="Cancel")
        self.progress.configure(value=0.0)
        self.status_var.set(f"Preparing {frame_count} frames…")
        output_directory = Path(folder_text)
        animation_snapshot = CameraAnimation()
        for frame in self.animation.frames:
            pose = self.animation.pose_at(frame)
            assert pose is not None
            animation_snapshot.set_keyframe(frame, pose)

        def report(frame: int, fraction: float, target: Path) -> None:
            self._results.put(("progress", (frame, fraction, target.name)))

        def worker() -> None:
            try:
                outputs = render_camera_sequence(
                    animation_snapshot, self.render_data, self.lighting, settings, output_directory, self._cancel, report
                )
                self._results.put(("complete", (outputs, self._cancel.is_set(), output_directory)))
            except Exception as exc:
                self._results.put(("error", exc))

        Thread(target=worker, name="camera-sequence-render", daemon=True).start()

    def _poll_results(self) -> None:
        try:
            while True:
                kind, payload = self._results.get_nowait()
                if kind == "progress":
                    frame, fraction, filename = payload
                    self.progress.configure(value=float(fraction) * 100.0)
                    self.status_var.set(f"Rendering frame {frame}: {filename} — {float(fraction):.0%}")
                elif kind == "complete":
                    outputs, cancelled, output_directory = payload
                    self._finish()
                    if cancelled:
                        self.status_var.set(f"Cancelled after {len(outputs)} completed frames")
                    else:
                        self.progress.configure(value=100.0)
                        self.status_var.set(f"Rendered {len(outputs)} PNG frames to {output_directory}")
                elif kind == "error":
                    self._finish()
                    self.status_var.set("Frame rendering failed")
                    messagebox.showerror("Render Camera Animation", str(payload), parent=self)
        except Empty:
            pass
        if self.winfo_exists():
            self.after(80, self._poll_results)

    def _finish(self) -> None:
        self._running = False
        self.render_button.configure(state="normal")
        self.cancel_button.configure(text="Close")

    def _close(self) -> None:
        if self._running:
            self._cancel.set()
            self.status_var.set("Cancelling after the current render strip…")
            return
        self.destroy()

    def _destroyed(self, event: tk.Event) -> None:
        if event.widget is self:
            self._cancel.set()

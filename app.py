from __future__ import annotations

import os
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import pygame

from storage import TaskStorage


MUSIC_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac"}


class ZenStationApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("ZenStation v1")
        self.geometry("1240x760")
        self.minsize(1080, 680)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.font_title = ctk.CTkFont(family="Roboto", size=28, weight="bold")
        self.font_h2 = ctk.CTkFont(family="Roboto", size=18, weight="bold")
        self.font_body = ctk.CTkFont(family="Roboto", size=14)

        self.configure(fg_color="#0D0F14")

        pygame.mixer.init()
        self.storage = TaskStorage("zenstation.db")

        self.music_folder: Path | None = None
        self.playlist: list[Path] = []
        self.current_track_index = 0
        self.current_track_length_sec = 1.0
        self.is_paused = False

        self.pomo_running = False
        self.pomo_paused = False
        self.pomo_mode = "work"
        self.pomo_work_min = 25
        self.pomo_break_min = 5
        self.pomo_total_sec = self.pomo_work_min * 60
        self.pomo_remaining_sec = self.pomo_total_sec

        self.task_vars: dict[int, ctk.BooleanVar] = {}

        self._build_layout()
        self._load_tasks()
        self._update_music_ui_loop()
        self._update_pomodoro_loop()

    def _build_layout(self) -> None:
        root = ctk.CTkFrame(self, fg_color="transparent")
        root.pack(fill="both", expand=True, padx=20, pady=20)
        root.grid_columnconfigure((0, 1), weight=1, uniform="col")
        root.grid_rowconfigure(1, weight=1)

        title = ctk.CTkLabel(
            root,
            text="ZenStation v1",
            font=self.font_title,
            text_color="#E6ECFF",
        )
        title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 14))

        self.player_card = ctk.CTkFrame(root, corner_radius=18, fg_color="#141924")
        self.player_card.grid(row=1, column=0, sticky="nsew", padx=(0, 10), pady=(0, 10))
        self._build_player_ui(self.player_card)

        right_col = ctk.CTkFrame(root, fg_color="transparent")
        right_col.grid(row=1, column=1, sticky="nsew", padx=(10, 0), pady=(0, 10))
        right_col.grid_rowconfigure((0, 1), weight=1, uniform="right")
        right_col.grid_columnconfigure(0, weight=1)

        self.tasks_card = ctk.CTkFrame(right_col, corner_radius=18, fg_color="#141924")
        self.tasks_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self._build_tasks_ui(self.tasks_card)

        self.pomo_card = ctk.CTkFrame(right_col, corner_radius=18, fg_color="#141924")
        self.pomo_card.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self._build_pomodoro_ui(self.pomo_card)

    def _build_player_ui(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(parent, text="Media Station", font=self.font_h2).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 4)
        )

        self.track_label = ctk.CTkLabel(
            parent, text="No track selected", font=self.font_body, text_color="#B7C4E2"
        )
        self.track_label.grid(row=1, column=0, sticky="w", padx=16)

        ctk.CTkButton(
            parent,
            text="Select music folder",
            corner_radius=10,
            command=self._select_music_folder,
        ).grid(row=2, column=0, sticky="w", padx=16, pady=(10, 8))

        controls = ctk.CTkFrame(parent, fg_color="transparent")
        controls.grid(row=3, column=0, sticky="w", padx=16, pady=(4, 8))

        ctk.CTkButton(controls, width=46, text="⏮", command=self._prev_track).pack(
            side="left", padx=(0, 8)
        )
        self.play_button = ctk.CTkButton(
            controls, width=70, text="▶ Play", command=self._toggle_play_pause
        )
        self.play_button.pack(side="left", padx=(0, 8))
        ctk.CTkButton(controls, width=46, text="⏭", command=self._next_track).pack(
            side="left"
        )

        self.progress = ctk.CTkProgressBar(parent, progress_color="#35D1FF")
        self.progress.grid(row=4, column=0, sticky="ew", padx=16, pady=(6, 2))
        self.progress.set(0)

        self.time_label = ctk.CTkLabel(parent, text="00:00 / 00:00", font=self.font_body)
        self.time_label.grid(row=5, column=0, sticky="w", padx=16, pady=(0, 8))

        vol_frame = ctk.CTkFrame(parent, fg_color="transparent")
        vol_frame.grid(row=6, column=0, sticky="ew", padx=16, pady=(0, 10))
        vol_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(vol_frame, text="🔊", font=self.font_body).grid(row=0, column=0)
        self.volume_slider = ctk.CTkSlider(
            vol_frame, from_=0, to=1, number_of_steps=100, command=self._set_volume
        )
        self.volume_slider.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        self.volume_slider.set(0.65)
        pygame.mixer.music.set_volume(0.65)

        self.playlist_box = ctk.CTkTextbox(
            parent,
            corner_radius=12,
            font=self.font_body,
            height=220,
            fg_color="#0F141E",
            border_width=1,
            border_color="#2A344A",
        )
        self.playlist_box.grid(row=7, column=0, sticky="nsew", padx=16, pady=(2, 14))
        self.playlist_box.insert("1.0", "Playlist is empty.\nChoose a folder to start.")
        self.playlist_box.configure(state="disabled")

    def _build_tasks_ui(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(parent, text="Task Manager", font=self.font_h2).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 10)
        )

        input_row = ctk.CTkFrame(parent, fg_color="transparent")
        input_row.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))
        input_row.grid_columnconfigure(0, weight=1)

        self.task_entry = ctk.CTkEntry(
            input_row,
            placeholder_text="Add a new task...",
            font=self.font_body,
            corner_radius=10,
        )
        self.task_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.task_entry.bind("<Return>", lambda _e: self._add_task())
        ctk.CTkButton(input_row, text="Add", width=90, command=self._add_task).grid(
            row=0, column=1
        )

        self.tasks_scroll = ctk.CTkScrollableFrame(
            parent, corner_radius=12, fg_color="#0F141E", border_width=1, border_color="#2A344A"
        )
        self.tasks_scroll.grid(row=2, column=0, sticky="nsew", padx=16, pady=(4, 14))
        self.tasks_scroll.grid_columnconfigure(0, weight=1)

    def _build_pomodoro_ui(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(parent, text="Pomodoro Core", font=self.font_h2).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 10)
        )

        self.pomo_mode_label = ctk.CTkLabel(
            parent, text="Mode: Focus", font=self.font_body, text_color="#9FB7FF"
        )
        self.pomo_mode_label.grid(row=1, column=0, columnspan=2, sticky="w", padx=16)

        self.pomo_time_label = ctk.CTkLabel(
            parent, text="25:00", font=ctk.CTkFont(family="Roboto", size=44, weight="bold")
        )
        self.pomo_time_label.grid(row=2, column=0, columnspan=2, pady=(4, 6))

        self.pomo_progress = ctk.CTkProgressBar(parent, progress_color="#8B5CF6")
        self.pomo_progress.grid(row=3, column=0, columnspan=2, sticky="ew", padx=16, pady=(2, 10))
        self.pomo_progress.set(0)

        ctk.CTkButton(parent, text="Start / Resume", command=self._start_pomodoro).grid(
            row=4, column=0, sticky="ew", padx=(16, 8), pady=(0, 8)
        )
        ctk.CTkButton(parent, text="Pause", command=self._pause_pomodoro).grid(
            row=4, column=1, sticky="ew", padx=(8, 16), pady=(0, 8)
        )
        ctk.CTkButton(parent, text="Reset", command=self._reset_pomodoro).grid(
            row=5, column=0, sticky="ew", padx=(16, 8), pady=(0, 14)
        )
        ctk.CTkButton(parent, text="Skip", command=self._skip_pomodoro).grid(
            row=5, column=1, sticky="ew", padx=(8, 16), pady=(0, 14)
        )

    def _select_music_folder(self) -> None:
        folder = filedialog.askdirectory(title="Select your music folder")
        if not folder:
            return

        selected_folder = Path(folder)
        tracks = sorted(
            [p for p in selected_folder.iterdir() if p.is_file() and p.suffix.lower() in MUSIC_EXTENSIONS]
        )
        if not tracks:
            messagebox.showwarning("No audio files", "No supported audio files found in selected folder.")
            return

        self.music_folder = selected_folder
        self.playlist = tracks
        self.current_track_index = 0
        self._render_playlist()
        self._load_track(self.current_track_index, autoplay=False)

    def _render_playlist(self) -> None:
        self.playlist_box.configure(state="normal")
        self.playlist_box.delete("1.0", "end")
        for idx, track in enumerate(self.playlist):
            cursor = "▶" if idx == self.current_track_index else "  "
            self.playlist_box.insert("end", f"{cursor} {idx + 1:02d}. {track.name}\n")
        self.playlist_box.configure(state="disabled")

    def _load_track(self, index: int, autoplay: bool = False) -> None:
        if not self.playlist:
            return

        self.current_track_index = index % len(self.playlist)
        track = self.playlist[self.current_track_index]
        pygame.mixer.music.load(str(track))
        sound_obj = pygame.mixer.Sound(str(track))
        self.current_track_length_sec = max(1.0, float(sound_obj.get_length()))
        self.track_label.configure(text=track.name)
        self.progress.set(0)
        self.time_label.configure(text=f"00:00 / {self._format_seconds(self.current_track_length_sec)}")
        self.render_play_button(False)
        self._render_playlist()
        if autoplay:
            pygame.mixer.music.play()
            self.is_paused = False
            self.render_play_button(True)

    def _toggle_play_pause(self) -> None:
        if not self.playlist:
            messagebox.showinfo("Playlist empty", "Select a folder with music first.")
            return

        if not pygame.mixer.music.get_busy() and not self.is_paused:
            self._load_track(self.current_track_index, autoplay=True)
            return

        if self.is_paused:
            pygame.mixer.music.unpause()
            self.is_paused = False
            self.render_play_button(True)
        else:
            pygame.mixer.music.pause()
            self.is_paused = True
            self.render_play_button(False)

    def _next_track(self) -> None:
        if not self.playlist:
            return
        self._load_track(self.current_track_index + 1, autoplay=True)

    def _prev_track(self) -> None:
        if not self.playlist:
            return
        self._load_track(self.current_track_index - 1, autoplay=True)

    def _set_volume(self, value: float) -> None:
        pygame.mixer.music.set_volume(float(value))

    def render_play_button(self, is_playing: bool) -> None:
        self.play_button.configure(text="⏸ Pause" if is_playing else "▶ Play")

    def _update_music_ui_loop(self) -> None:
        if self.playlist:
            if pygame.mixer.music.get_busy():
                current_sec = max(0.0, pygame.mixer.music.get_pos() / 1000.0)
                progress_value = min(1.0, current_sec / self.current_track_length_sec)
                self.progress.set(progress_value)
                self.time_label.configure(
                    text=f"{self._format_seconds(current_sec)} / {self._format_seconds(self.current_track_length_sec)}"
                )
                self.render_play_button(True)
            elif not self.is_paused and self.playlist:
                self._load_track(self.current_track_index + 1, autoplay=True)

        self.after(300, self._update_music_ui_loop)

    def _load_tasks(self) -> None:
        for widget in self.tasks_scroll.winfo_children():
            widget.destroy()

        self.task_vars.clear()
        tasks = self.storage.list_tasks()
        if not tasks:
            ctk.CTkLabel(
                self.tasks_scroll,
                text="No tasks yet. Add your first one.",
                font=self.font_body,
                text_color="#91A2C8",
            ).pack(anchor="w", padx=8, pady=8)
            return

        for task_id, title, completed in tasks:
            row = ctk.CTkFrame(self.tasks_scroll, fg_color="transparent")
            row.pack(fill="x", padx=6, pady=4)

            var = ctk.BooleanVar(value=bool(completed))
            self.task_vars[task_id] = var

            checkbox = ctk.CTkCheckBox(
                row,
                text=title,
                variable=var,
                command=lambda tid=task_id, v=var: self._toggle_task(tid, v),
                font=self.font_body,
            )
            checkbox.pack(side="left", fill="x", expand=True)

            ctk.CTkButton(
                row,
                text="✕",
                width=32,
                corner_radius=8,
                fg_color="#2B2235",
                hover_color="#402B4D",
                command=lambda tid=task_id: self._delete_task(tid),
            ).pack(side="right", padx=(8, 0))

    def _add_task(self) -> None:
        title = self.task_entry.get().strip()
        if not title:
            return
        self.storage.add_task(title)
        self.task_entry.delete(0, "end")
        self._load_tasks()

    def _toggle_task(self, task_id: int, var: ctk.BooleanVar) -> None:
        self.storage.update_task_status(task_id, var.get())

    def _delete_task(self, task_id: int) -> None:
        self.storage.delete_task(task_id)
        self._load_tasks()

    def _start_pomodoro(self) -> None:
        self.pomo_running = True
        self.pomo_paused = False

    def _pause_pomodoro(self) -> None:
        self.pomo_paused = True

    def _reset_pomodoro(self) -> None:
        self.pomo_running = False
        self.pomo_paused = False
        self.pomo_mode = "work"
        self.pomo_total_sec = self.pomo_work_min * 60
        self.pomo_remaining_sec = self.pomo_total_sec
        self._render_pomodoro()

    def _skip_pomodoro(self) -> None:
        self._switch_pomodoro_mode()

    def _switch_pomodoro_mode(self) -> None:
        self.pomo_mode = "break" if self.pomo_mode == "work" else "work"
        self.pomo_total_sec = (
            self.pomo_break_min * 60 if self.pomo_mode == "break" else self.pomo_work_min * 60
        )
        self.pomo_remaining_sec = self.pomo_total_sec
        self._render_pomodoro()

    def _update_pomodoro_loop(self) -> None:
        if self.pomo_running and not self.pomo_paused:
            self.pomo_remaining_sec -= 1
            if self.pomo_remaining_sec <= 0:
                self._switch_pomodoro_mode()
            self._render_pomodoro()
        self.after(1000, self._update_pomodoro_loop)

    def _render_pomodoro(self) -> None:
        self.pomo_time_label.configure(text=self._format_mmss(self.pomo_remaining_sec))
        is_focus = self.pomo_mode == "work"
        self.pomo_mode_label.configure(text=f"Mode: {'Focus' if is_focus else 'Break'}")
        self.pomo_progress.configure(progress_color="#8B5CF6" if is_focus else "#22C55E")
        spent = max(0, self.pomo_total_sec - self.pomo_remaining_sec)
        self.pomo_progress.set(min(1.0, spent / max(1, self.pomo_total_sec)))

    @staticmethod
    def _format_seconds(seconds: float) -> str:
        total = int(seconds)
        mm = total // 60
        ss = total % 60
        return f"{mm:02d}:{ss:02d}"

    @staticmethod
    def _format_mmss(seconds: int) -> str:
        mm = seconds // 60
        ss = seconds % 60
        return f"{mm:02d}:{ss:02d}"

    def on_close(self) -> None:
        pygame.mixer.music.stop()
        pygame.mixer.quit()
        self.destroy()


def main() -> None:
    app = ZenStationApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()


if __name__ == "__main__":
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    main()

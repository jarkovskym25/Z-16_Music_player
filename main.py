import os
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

# Proměnná SDL musí být nastavena PŘED importem pygame.
# Pokud DirectSound na daném počítači nefunguje, lze tento řádek zakomentovat
# a nechat pygame vybrat výchozí zvukový ovladač.
os.environ.setdefault("SDL_AUDIODRIVER", "directsound")

import pygame
from mutagen import File as MutagenFile


SUPPORTED_FORMATS = (".mp3", ".wav", ".ogg")
SONGS_FOLDER = Path("songs")


class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Music Player")
        self.root.geometry("850x650")
        self.root.minsize(700, 520)
        self.root.configure(bg="#181818")

        self.all_tracks = []
        self.active_tracks = []
        self.visible_tracks = []
        self.current_track = None
        self.playing = False
        self.paused = False
        self.repeat = False
        self.audio_ok = False
        self.audio_error = ""

        self.search_var = tk.StringVar()
        self.volume_var = tk.DoubleVar(value=0.7)
        self.repeat_var = tk.BooleanVar(value=False)

        self._init_audio()
        self._build_gui()

        SONGS_FOLDER.mkdir(exist_ok=True)
        self.scan_library(SONGS_FOLDER, show_message=False)

        self.root.protocol("WM_DELETE_WINDOW", self.close_player)
        self.root.after(500, self.update_player)

        if not self.audio_ok:
            self.status_label.config(text="Zvuk není dostupný – knihovnu lze spravovat")
            self.root.after(
                400,
                lambda: messagebox.showwarning(
                    "Zvuk není dostupný",
                    "Program se spustil, ale nepodařilo se inicializovat zvuk.\n\n"
                    f"Podrobnosti: {self.audio_error}\n\n"
                    "Zkontroluj ve Windows Nastavení > Systém > Zvuk, "
                    "že je vybrané a funkční výstupní zařízení. "
                    "Potom program znovu spusť."
                )
            )

    def _init_audio(self):
        """Inicializuje mixer pouze jednou; při chybě nechá GUI běžet."""
        try:
            pygame.mixer.pre_init(44100, -16, 2, 1024)
            pygame.init()
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.audio_ok = pygame.mixer.get_init() is not None
            if not self.audio_ok:
                self.audio_error = "Pygame mixer se neinicializoval."
        except (pygame.error, OSError) as exc:
            self.audio_ok = False
            self.audio_error = str(exc)
            try:
                pygame.mixer.quit()
            except Exception:
                pass

    def _build_gui(self):
        title_label = tk.Label(
            self.root, text="MUSIC PLAYER",
            font=("Arial", 25, "bold"),
            fg="white", bg="#181818"
        )
        title_label.pack(pady=14)

        search_frame = tk.Frame(self.root, bg="#181818")
        search_frame.pack(fill="x", padx=20)

        tk.Label(
            search_frame, text="Vyhledávání:",
            fg="white", bg="#181818"
        ).pack(side="left")

        self.search_var.trace_add("write", self.search_tracks)
        tk.Entry(
            search_frame, textvariable=self.search_var,
            font=("Arial", 12), width=38
        ).pack(side="left", padx=10)

        self.track_list = tk.Listbox(
            self.root, bg="#252525", fg="white",
            font=("Arial", 11), selectbackground="#555555",
            height=14, activestyle="dotbox"
        )
        self.track_list.pack(fill="both", expand=True, padx=20, pady=14)
        self.track_list.bind("<Double-Button-1>", self.play_selected)

        self.info_label = tk.Label(
            self.root, text="Vyber skladbu",
            fg="white", bg="#181818", font=("Arial", 11),
            justify="center"
        )
        self.info_label.pack(pady=4)

        self.status_label = tk.Label(
            self.root, text="Připraveno",
            fg="#aaaaaa", bg="#181818"
        )
        self.status_label.pack(pady=4)

        control_frame = tk.Frame(self.root, bg="#181818")
        control_frame.pack(pady=9)

        button_style = {
            "bg": "#333333", "fg": "white",
            "font": ("Arial", 10, "bold"), "width": 10,
            "activebackground": "#555555",
            "activeforeground": "white",
            "relief": "flat", "padx": 4, "pady": 5
        }

        tk.Button(
            control_frame, text="Předchozí",
            command=self.previous_track, **button_style
        ).pack(side="left", padx=3)

        tk.Button(
            control_frame, text="Přehrát",
            command=self.play_selected, **button_style
        ).pack(side="left", padx=3)

        self.pause_button = tk.Button(
            control_frame, text="Pauza",
            command=self.pause_music, **button_style
        )
        self.pause_button.pack(side="left", padx=3)

        tk.Button(
            control_frame, text="Stop",
            command=self.stop_music, **button_style
        ).pack(side="left", padx=3)

        tk.Button(
            control_frame, text="Další",
            command=self.next_track, **button_style
        ).pack(side="left", padx=3)

        volume_frame = tk.Frame(self.root, bg="#181818")
        volume_frame.pack(pady=8)

        tk.Label(
            volume_frame, text="Hlasitost:",
            fg="white", bg="#181818"
        ).pack(side="left", padx=5)

        tk.Scale(
            volume_frame, from_=0, to=1, resolution=0.01,
            orient="horizontal", variable=self.volume_var,
            command=self.change_volume, length=150,
            bg="#181818", fg="white", troughcolor="#555555",
            highlightthickness=0
        ).pack(side="left")

        tk.Checkbutton(
            volume_frame, text="Opakovat skladbu",
            variable=self.repeat_var, command=self.toggle_repeat,
            bg="#181818", fg="white", selectcolor="#333333",
            activebackground="#181818", activeforeground="white"
        ).pack(side="left", padx=14)

        library_frame = tk.Frame(self.root, bg="#181818")
        library_frame.pack(pady=12)

        tk.Button(
            library_frame, text="Načíst složku",
            command=self.add_folder, **button_style
        ).pack(side="left", padx=4)

        tk.Button(
            library_frame, text="Uložit playlist",
            command=self.save_playlist, **button_style
        ).pack(side="left", padx=4)

        tk.Button(
            library_frame, text="Otevřít playlist",
            command=self.load_playlist, **button_style
        ).pack(side="left", padx=4)

    @staticmethod
    def format_time(seconds):
        seconds = max(0, int(seconds or 0))
        return f"{seconds // 60:02}:{seconds % 60:02}"

    @staticmethod
    def get_track_info(path):
        title = Path(path).stem
        artist = "Neznámý interpret"
        duration = 0

        try:
            audio = MutagenFile(path)
            if audio is not None:
                if getattr(audio, "info", None):
                    duration = getattr(audio.info, "length", 0) or 0
                tags = getattr(audio, "tags", None)
                if tags:
                    raw_title = tags.get("title") or tags.get("TIT2")
                    raw_artist = tags.get("artist") or tags.get("TPE1")
                    if raw_title:
                        title = str(raw_title[0] if isinstance(raw_title, list) else raw_title)
                    if raw_artist:
                        artist = str(raw_artist[0] if isinstance(raw_artist, list) else raw_artist)
        except Exception:
            pass

        return title, artist, duration

    def scan_library(self, folder, show_message=True):
        folder_path = Path(folder)
        if not folder_path.exists():
            messagebox.showerror("Chyba", "Vybraná složka neexistuje.")
            return

        self.all_tracks = sorted(
            (
                str(file.resolve())
                for file in folder_path.rglob("*")
                if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS
            ),
            key=lambda item: Path(item).name.lower()
        )
        self.set_active_tracks(self.all_tracks)

        if show_message:
            messagebox.showinfo(
                "Hudební knihovna",
                f"Načteno skladeb: {len(self.all_tracks)}"
            )

    def set_active_tracks(self, tracks):
        self.active_tracks = list(dict.fromkeys(tracks))
        self.search_tracks()

    def search_tracks(self, *_):
        query = self.search_var.get().strip().lower()
        self.visible_tracks = [
            path for path in self.active_tracks
            if query in Path(path).stem.lower()
        ]

        self.track_list.delete(0, tk.END)
        for path in self.visible_tracks:
            title, artist, _ = self.get_track_info(path)
            self.track_list.insert(tk.END, f"{title} — {artist}")

        if self.current_track and self.current_track not in self.visible_tracks:
            self.track_list.selection_clear(0, tk.END)

    def _require_audio(self):
        if not self.audio_ok or pygame.mixer.get_init() is None:
            messagebox.showerror(
                "Zvuk není dostupný",
                "Přehrávání nelze spustit, protože zvukový mixer není "
                "inicializovaný.\n\n"
                f"Chyba: {self.audio_error or 'Zvukové zařízení není dostupné.'}"
            )
            return False
        return True

    def play_track(self, index):
        if not self.visible_tracks or not (0 <= index < len(self.visible_tracks)):
            return
        if not self._require_audio():
            return

        path = self.visible_tracks[index]
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.volume_var.get())
            pygame.mixer.music.play()

            self.current_track = path
            self.playing = True
            self.paused = False

            title, artist, duration = self.get_track_info(path)
            self.info_label.config(
                text=f"{title}\nInterpret: {artist}\nDélka: {self.format_time(duration)}"
            )
            self.status_label.config(text=f"Přehrávání: {title}")
            self.track_list.selection_clear(0, tk.END)
            self.track_list.selection_set(index)
            self.track_list.activate(index)
            self.pause_button.config(text="Pauza")
        except (pygame.error, OSError) as exc:
            self.playing = False
            self.paused = False
            messagebox.showerror("Chyba přehrávání", str(exc))

    def play_selected(self, event=None):
        selection = self.track_list.curselection()
        if selection:
            self.play_track(selection[0])
        elif self.visible_tracks:
            self.play_track(0)

    def pause_music(self):
        if not self.playing or not self._require_audio():
            return
        try:
            if self.paused:
                pygame.mixer.music.unpause()
                self.paused = False
                self.pause_button.config(text="Pauza")
                self.status_label.config(text="Přehrávání")
            else:
                pygame.mixer.music.pause()
                self.paused = True
                self.pause_button.config(text="Pokračovat")
                self.status_label.config(text="Pozastaveno")
        except pygame.error as exc:
            messagebox.showerror("Chyba zvuku", str(exc))

    def stop_music(self):
        if self.audio_ok and pygame.mixer.get_init() is not None:
            try:
                pygame.mixer.music.stop()
            except pygame.error:
                pass
        self.playing = False
        self.paused = False
        self.pause_button.config(text="Pauza")
        self.status_label.config(text="Zastaveno")

    def _current_visible_index(self):
        if self.current_track in self.visible_tracks:
            return self.visible_tracks.index(self.current_track)
        return -1

    def next_track(self):
        if not self.visible_tracks:
            return
        index = self._current_visible_index()
        self.play_track((index + 1) % len(self.visible_tracks))

    def previous_track(self):
        if not self.visible_tracks:
            return
        index = self._current_visible_index()
        self.play_track((index - 1) % len(self.visible_tracks))

    def change_volume(self, value):
        if self.audio_ok and pygame.mixer.get_init() is not None:
            try:
                pygame.mixer.music.set_volume(float(value))
            except pygame.error:
                pass

    def toggle_repeat(self):
        self.repeat = self.repeat_var.get()

    def add_folder(self):
        folder = filedialog.askdirectory(title="Vyber složku s hudbou")
        if folder:
            self.scan_library(folder)

    def save_playlist(self):
        if not self.active_tracks:
            messagebox.showwarning("Playlist", "Hudební knihovna je prázdná.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".m3u",
            filetypes=[("Playlist M3U", "*.m3u")]
        )
        if not filename:
            return

        try:
            with open(filename, "w", encoding="utf-8") as file:
                file.write("#EXTM3U\n")
                for track in self.active_tracks:
                    file.write(str(Path(track).resolve()) + "\n")
            messagebox.showinfo("Playlist", "Playlist byl uložen.")
        except OSError as exc:
            messagebox.showerror("Chyba ukládání", str(exc))

    def load_playlist(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Playlist M3U", "*.m3u")]
        )
        if not filename:
            return

        tracks = []
        try:
            playlist_folder = Path(filename).parent
            with open(filename, "r", encoding="utf-8-sig") as file:
                for line in file:
                    item = line.strip()
                    if not item or item.startswith("#"):
                        continue
                    path = Path(item)
                    if not path.is_absolute():
                        path = playlist_folder / path
                    if path.is_file() and path.suffix.lower() in SUPPORTED_FORMATS:
                        tracks.append(str(path.resolve()))

            self.set_active_tracks(tracks)
            messagebox.showinfo("Playlist", f"Načteno skladeb: {len(tracks)}")
        except OSError as exc:
            messagebox.showerror("Chyba načítání", str(exc))

    def update_player(self):
        if self.audio_ok and self.playing and not self.paused:
            try:
                if pygame.mixer.get_init() is not None and not pygame.mixer.music.get_busy():
                    self.playing = False
                    if self.repeat and self.current_track in self.visible_tracks:
                        self.play_track(self.visible_tracks.index(self.current_track))
                    elif self.visible_tracks:
                        self.next_track()
            except pygame.error:
                self.playing = False
                self.status_label.config(text="Přehrávání bylo přerušeno")

        self.root.after(500, self.update_player)

    def close_player(self):
        self.playing = False
        if self.audio_ok and pygame.mixer.get_init() is not None:
            try:
                pygame.mixer.music.stop()
                pygame.mixer.quit()
            except pygame.error:
                pass
        try:
            pygame.quit()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MusicPlayer(root)
    root.mainloop()


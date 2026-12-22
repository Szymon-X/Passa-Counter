#importy

import calendar
import colorsys
import json
import random
import sys
from datetime import datetime, timedelta, date
from pathlib import Path
from tkinter import messagebox  
from tkinter import Label
from unicodedata import name
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageSequence, ImageTk



passas = []
bullshit_quotes = ["99% ludzi odpuszcza przed największą wygraną", "Wytrwałość jest najważniejsza", "Sukces to podróż, a nie cel", "Nigdy się nie poddawaj!", "Nie dajmy się eurokołchozowi! Nie dajmy się Żydowskim lobbystą!", "Szczęść Boże.","Stop ukrainizacji Polski.","Człowiek wolny nie czeka na zgodę tłumu.","Precz z komuną!", "To jest zamach na wolność Polaków!","Jeżeli się boisz już jesteś niewolnikiem!"  ]
PASSA_RANKS = (
    (0, "Common Passa"),
    (10, "Uncommon Passa"),
    (25, "Rare Passa"),
    (50, "Epic Passa"),
    (100, "Super Passa"),
    (150, "Legendary Passa"),
    (250, "Mythical Passa"),
    (400, "GODLIKE PASSA"),
)
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
ASSET_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))
DATA_FILE = APP_DIR / "passas.json"
SETTINGS_FILE = APP_DIR / "settings.json"
APP_BACKGROUND = "#C4C7A3"
BUTTON_BACKGROUND = "#A3A685"
BUTTON_ACTIVE_BACKGROUND = "#777A5E"
TEXT_FOREGROUND = "#111111"
ENTRY_BACKGROUND = "#F5F5E8"
settings = {"dark_mode": False, "confirm_reset": True}
button = None
passaINDEX = None
high_score_label = None
passa_rank_label = None
Next_goal_label = None
Next_goal_progress = None
passaPLUS = None
passaMINUS = None
fire_label = None
fire_photo = None
fire_animation_id = None
fire_frame_index = 0
type_button = None
tipe = "Normal"
index = 0
change = True
gif_frames = []
gif_durations = []
speaker_label = None
speaker_quote_label = None
speaker_images = []
speaker_idle_image = None
speaker_typing = False
speaker_animation_id = None
with Image.open(ASSET_DIR / "fire_gif.gif") as gif:
    default_gif_duration = gif.info.get("duration", 100)
    for frame in ImageSequence.Iterator(gif):
        gif_durations.append(frame.info.get("duration", default_gif_duration))
        frame = frame.convert("RGBA")
        frame.thumbnail((200, 200), Image.Resampling.LANCZOS)
        gif_frames.append(frame)


def fire_color_adjustments(count):
    progress = min(max(count, 0), 400) / 400
    hue_shift = round(131 * progress)
    saturation_factor = 0.75 + 0.25 * progress
    return hue_shift, saturation_factor


def fire_color_for_count(count):
    hue_shift, saturation_factor = fire_color_adjustments(count)
    hue, saturation, value = Image.new("RGB", (1, 1), "orange").convert("HSV").getpixel((0, 0))
    color = Image.new(
        "HSV",
        (1, 1),
        ((hue + hue_shift) % 256, int(saturation * saturation_factor), value),
    ).convert("RGB")
    red, green, blue = color.getpixel((0, 0))
    return f"#{red:02x}{green:02x}{blue:02x}"


def fire_image_for_count(count, frame_index=0):
    hue_shift, saturation_factor = fire_color_adjustments(count)
    frame = gif_frames[frame_index]
    hue, saturation, value = frame.convert("HSV").split()
    hue = hue.point(lambda channel: (channel + hue_shift) % 256)
    saturation = saturation.point(lambda channel: int(channel * saturation_factor))
    colored = Image.merge("HSV", (hue, saturation, value)).convert("RGBA")
    colored.putalpha(frame.getchannel("A"))
    return colored


def passa_rank_for_count(count):
    rank_index = 0
    for index, (threshold, _) in enumerate(PASSA_RANKS):
        if count < threshold:
            break
        rank_index = index

    hue = 0.6 * (len(PASSA_RANKS) - rank_index - 1) / (len(PASSA_RANKS) - 1)
    red, green, blue = colorsys.hsv_to_rgb(hue, 0.9, 1)
    color = f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"
    return PASSA_RANKS[rank_index][1], color


def update_passa_index():
    global passaINDEX, fire_label, fire_photo, high_score_label, passa_rank_label, Next_goal_label, Next_goal_progress, fire_frame_index
    if 0 <= index < len(passas) and passaINDEX is not None:
        selected_passa = passas[index]
        passaINDEX.config(text=f"Passa count: {selected_passa.passa}")
        high_score_label.config(text=f"High score: {selected_passa.high_score}")
        if passa_rank_label is not None:
            rank, color = passa_rank_for_count(selected_passa.passa)
            passa_rank_label.config(text=rank, fg=color)
        if Next_goal_label is not None:
            Next_goal_label.config(text=f"Next goal: {selected_passa.next_checkpoint}")
        if Next_goal_progress is not None and selected_passa.checkpoint_interval > 0:
            interval = selected_passa.checkpoint_interval
            previous_goal = selected_passa.next_checkpoint - interval
            progress = selected_passa.passa - previous_goal
            Next_goal_progress["maximum"] = interval
            Next_goal_progress["value"] = min(max(progress, 0), interval)
            style.configure(
                "Fire.Horizontal.TProgressbar",
                background=fire_color_for_count(selected_passa.passa),
            )
        if fire_label is not None:
            fire_photo = ImageTk.PhotoImage(
                fire_image_for_count(selected_passa.passa, fire_frame_index)
            )
            fire_label.config(image=fire_photo)


def animate_fire():
    global fire_animation_id, fire_frame_index, fire_photo
    fire_animation_id = None
    if fire_label is None or not fire_label.winfo_exists():
        return
    fire_frame_index = (fire_frame_index + 1) % len(gif_frames)
    fire_photo = ImageTk.PhotoImage(
        fire_image_for_count(passas[index].passa, fire_frame_index)
    )
    fire_label.config(image=fire_photo)
    fire_animation_id = root.after(gif_durations[fire_frame_index], animate_fire)

def sprawdz(tekst):
    return tekst.isdigit() or tekst == ""

def left():
    global index
    if index > 0:
        index -= 1
        start_passa()

def right():
    global index
    if index < len(passas) - 1:
        index += 1
        start_passa()
    elif index < len(passas):
        index += 1
        start_passa()

def toggle_type():
        global tipe, type_button
        if tipe == "Normal":
            tipe = "Time-Related"
        else:
            tipe = "Normal"
        type_button.config(text=f"New Passa type: {tipe}")


def load_settings():
    if not SETTINGS_FILE.exists():
        bundled_settings = ASSET_DIR / "settings.json"
        if bundled_settings.exists():
            try:
                SETTINGS_FILE.write_text(
                    bundled_settings.read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            except OSError:
                pass
    if not SETTINGS_FILE.exists():
        return
    try:
        saved_settings = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        messagebox.showerror("Settings error", f"Could not load settings:\n{error}", parent=root)
        return
    if not isinstance(saved_settings, dict):
        messagebox.showerror("Settings error", "Settings file must contain a JSON object.", parent=root)
        return
    for key in settings:
        value = saved_settings.get(key, settings[key])
        if isinstance(value, bool):
            settings[key] = value
        else:
            messagebox.showerror("Settings error", f"Invalid value for setting '{key}'.", parent=root)


def save_settings():
    try:
        SETTINGS_FILE.write_text(
            json.dumps(settings, indent=2),
            encoding="utf-8",
        )
    except OSError as error:
        messagebox.showerror("Settings error", f"Could not save settings:\n{error}", parent=root)


def apply_theme():
    global APP_BACKGROUND, BUTTON_BACKGROUND, BUTTON_ACTIVE_BACKGROUND
    global TEXT_FOREGROUND, ENTRY_BACKGROUND
    if settings["dark_mode"]:
        APP_BACKGROUND = "#202421"
        BUTTON_BACKGROUND = "#3B463F"
        BUTTON_ACTIVE_BACKGROUND = "#56655A"
        TEXT_FOREGROUND = "#F1F1E8"
        ENTRY_BACKGROUND = "#303832"
    else:
        APP_BACKGROUND = "#C4C7A3"
        BUTTON_BACKGROUND = "#A3A685"
        BUTTON_ACTIVE_BACKGROUND = "#777A5E"
        TEXT_FOREGROUND = "#111111"
        ENTRY_BACKGROUND = "#F5F5E8"
    root.configure(bg=APP_BACKGROUND)
    root.option_add("*Button.activeBackground", BUTTON_ACTIVE_BACKGROUND)
    root.option_add("*Button.foreground", TEXT_FOREGROUND)
    root.option_add("*Label.foreground", TEXT_FOREGROUND)
    root.option_add("*Entry.background", ENTRY_BACKGROUND)
    root.option_add("*Entry.foreground", TEXT_FOREGROUND)
    root.option_add("*Entry.insertBackground", TEXT_FOREGROUND)
    style.configure(
        "Fire.Horizontal.TProgressbar",
        background="orange",
        troughcolor=APP_BACKGROUND,
    )

class Passa:
    def __init__(self, name, tipe, reset_timer, checkpoint_interval, passa=0, last_date=None, end_time=None, high_score=0, next_checkpoint=0):
        self.name = name
        self.last_date = last_date or date.today()
        self.end_time = end_time
        self.passa = passa
        self.type = tipe
        self.reset_timer = reset_timer
        self.high_score = high_score
        self.next_checkpoint = checkpoint_interval if next_checkpoint == 0 else next_checkpoint
        self.checkpoint_interval = checkpoint_interval

    def to_dict(self):
        return {
            "name": self.name,
            "type": self.type,
            "passa": self.passa,
            "reset_timer": self.reset_timer,
            "last_date": self.last_date.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "high_score": self.high_score,
            "next_checkpoint": self.next_checkpoint,
            "checkpoint_interval": self.checkpoint_interval
        }

    def update_high_score(self):
        if self.passa > self.high_score:
            self.high_score = self.passa
            save_passas()

    def update_next_checkpoint(self):
        if self.checkpoint_interval <= 0:
            return
        previous_checkpoint = self.next_checkpoint
        if self.next_checkpoint <= self.passa:
            steps = (self.passa - self.next_checkpoint) // self.checkpoint_interval + 1
            self.next_checkpoint += steps * self.checkpoint_interval
        if self.next_checkpoint - self.checkpoint_interval > self.passa:
            steps = (
                self.next_checkpoint
                - self.checkpoint_interval
                - self.passa
                - 1
            ) // self.checkpoint_interval + 1
            self.next_checkpoint -= steps * self.checkpoint_interval
        if self.next_checkpoint != previous_checkpoint:
            save_passas()

    def check_timed_passa(self):
        now = date.today()
        if self.type == "Time-Related":
            days_since_last_date = (now - self.last_date).days
            if days_since_last_date == 1:
                self.passa += 1
                self.update_high_score()
            elif (
                days_since_last_date > self.reset_timer
                and self.reset_timer != 0
            ):
                self.passa = 0
            if days_since_last_date > 0:
                self.last_date = now
                self.update_next_checkpoint()
                save_passas()
        else:
            if (
                self.reset_timer != 0
                and (now - self.last_date).days > self.reset_timer
            ):
                self.passa = 0
                self.last_date = now
                self.update_next_checkpoint()
                save_passas()
        update_passa_index()

    def end_passa(self):
        self.end_time = datetime.now()
        save_passas()

    def add_passa(self):
        self.passa += 1
        self.last_date = date.today()
        self.update_high_score()
        self.update_next_checkpoint()
        save_passas()
        update_passa_index()

    def subtract_passa(self):
        if self.passa > 0:
            self.passa -= 1
            self.last_date = date.today()
            save_passas()
            self.update_next_checkpoint()
            update_passa_index()
        else:
            messagebox.showinfo("Info", "Passa count cannot be negative.")

    def reset_passa(self):
        if settings["confirm_reset"] and not messagebox.askyesno(
            "Reset Passa",
            f"Reset the count for '{self.name}' to zero?",
            parent=root,
        ):
            return
        self.passa = 0
        self.last_date = date.today()
        save_passas()
        self.update_next_checkpoint()
        update_passa_index()

def save_passas():
    try:
        DATA_FILE.write_text(
            json.dumps([passa.to_dict() for passa in passas], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as error:
        messagebox.showerror("Save error", f"Could not save passes:\n{error}", parent=root)


def load_passas():
    global passas
    if not DATA_FILE.exists():
        bundled_passas = ASSET_DIR / "passas.json"
        if bundled_passas.exists():
            try:
                DATA_FILE.write_text(
                    bundled_passas.read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            except OSError:
                pass
    if not DATA_FILE.exists():
        return
    try:
        saved_passas = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(saved_passas, list):
            raise ValueError("Passa data must contain a JSON array.")
        passas = [
            Passa(
                name=item["name"],
                tipe=item["type"],
                reset_timer=int(item["reset_timer"]),
                passa=item["passa"],
                last_date=date.fromisoformat(item["last_date"]),
                end_time=datetime.fromisoformat(item["end_time"]) if item["end_time"] else None,
                high_score=item.get("high_score", 0),
                next_checkpoint=item.get("next_checkpoint", 0),
                checkpoint_interval=item.get("checkpoint_interval", 10)
            )
            for item in saved_passas
        ]
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        messagebox.showerror("Load error", f"Could not load saved passes:\n{error}", parent=root)


def delete_passa():
    global index
    if not (0 <= index < len(passas)):
        return
    selected_passa = passas[index]
    if messagebox.askyesno("Delete passa", f"Delete '{selected_passa.name}'?", parent=root):
        passas.pop(index)
        index = min(index, max(0, len(passas) - 1))
        save_passas()
        start_passa()


def start_passa():
    global type_button, Next_goal_label, Next_goal_progress, button, passaINDEX, passaPLUS, passaMINUS, fire_label, fire_photo, high_score_label, passa_rank_label
    global fire_animation_id, fire_frame_index, speaker_animation_id, speaker_typing

    if speaker_animation_id is not None:
        root.after_cancel(speaker_animation_id)
        speaker_animation_id = None
    speaker_typing = False
    if fire_animation_id is not None:
        root.after_cancel(fire_animation_id)
        fire_animation_id = None
    fire_frame_index = 0
    for widget in root.winfo_children():
        widget.destroy()
    passaINDEX = None
    passa_rank_label = None
    Next_goal_label = None
    Next_goal_progress = None
    fire_label = None

    lt = tk.Button(root, height=50, width=5, text="<", command=left, bg=BUTTON_BACKGROUND)
    rt = tk.Button(root, height=50, width=5, text=">", command=right, bg=BUTTON_BACKGROUND)
    lt.pack(side="left", padx=10, pady=10)
    rt.pack(side="right", padx=10, pady=10)
    vcmd = (root.register(sprawdz), "%P")
    if 0 <= index < len(passas):
        tk.Button(
            root,
            text="Menu",
            command=main_meni,
            bg=BUTTON_BACKGROUND,
            width=8,
        ).place(relx=0.5, rely=0.02, anchor="n")
        selected_passa = passas[index]
        delete_button = tk.Button(root, text="X",width=3, height=2, command=delete_passa, bg=BUTTON_BACKGROUND)
        delete_button.place(relx=0.90, rely=0.02, anchor="ne",)
        title = tk.Label(root, text=selected_passa.name, font=("Helvetica", 16), width=15, height=2, bg=APP_BACKGROUND)
        rank, rank_color = passa_rank_for_count(selected_passa.passa)
        passa_rank_label = tk.Label(
            root,
            text=rank,
            font=("Helvetica", 14, "bold"),
            fg=rank_color,
            bg=APP_BACKGROUND,
        )
        passaINDEX = tk.Label(root, text=f"Passa count: {selected_passa.passa}", font=("Helvetica", 16), bg=APP_BACKGROUND)
        passaPLUS = tk.Button(root, text="+", command=selected_passa.add_passa, bg=BUTTON_BACKGROUND)
        passaMINUS = tk.Button(root, text="-", command=selected_passa.subtract_passa, bg=BUTTON_BACKGROUND)
        passaRESET = tk.Button(root, text="Reset", command=selected_passa.reset_passa, bg=BUTTON_BACKGROUND)
        fire_photo = ImageTk.PhotoImage(fire_image_for_count(selected_passa.passa))
        Last_date_label = tk.Label(root, text=f"Last date: {selected_passa.last_date.isoformat()}", font=("Helvetica", 12), bg=APP_BACKGROUND)
        Next_date_label = tk.Label(root, text=f"Next date: {(selected_passa.last_date + timedelta(days=1)).isoformat()}", font=("Helvetica", 12), bg=APP_BACKGROUND)
        Next_goal_label = tk.Label(root, text=f"Next goal: {selected_passa.next_checkpoint}", font=("Helvetica", 12), bg=APP_BACKGROUND)
        Next_goal_progress = ttk.Progressbar(
            root,
            length=200,
            mode="determinate",
            maximum=max(selected_passa.checkpoint_interval, 1),
            style="Fire.Horizontal.TProgressbar",
        )
        if selected_passa.reset_timer != 0:
            reset_in_label = tk.Label(root, text=f"Reset every {selected_passa.reset_timer} days of inactivity", font=("Helvetica", 12), bg=APP_BACKGROUND)
        else:
            reset_in_label = tk.Label(root, text=f"Reset function disabled", font=("Helvetica", 12), bg=APP_BACKGROUND)
        high_score_label = tk.Label(root, text=f"High score: {selected_passa.high_score}", font=("Helvetica", 12), bg=APP_BACKGROUND)
        fire_label = Label(root, image=fire_photo, bg=APP_BACKGROUND)
        fire_animation_id = root.after(gif_durations[0], animate_fire)
        title.pack(pady=2)
        passa_rank_label.pack(pady=2)
        fire_label.pack(pady=2)
        high_score_label.pack(pady=5)
        passaINDEX.pack(pady=10)
        reset_in_label.pack(pady=5)
        if not selected_passa.type == "Time-Related":
            selected_passa.check_timed_passa()
            passaPLUS.pack(pady=5)
            passaMINUS.pack(pady=5)
            passaRESET.pack(pady=5)
        else:
            selected_passa.check_timed_passa()
            Last_date_label.pack(pady=5)
            Next_date_label.pack(pady=5)
        if selected_passa.checkpoint_interval > 0:
            if selected_passa.next_checkpoint == 0:
                Next_goal_label.config(text=f"Next goal: {selected_passa.checkpoint_interval}")
            Next_goal_label.pack(pady=5)
            Next_goal_progress.pack()
            update_passa_index()
                
        
    else:
        tk.Label(root, text="Enter new Passa name", font=("Helvetica", 16), width=20, height=2, bg=APP_BACKGROUND).pack(pady=25)
        name_entry = tk.Entry(root, font=("Helvetica", 16), width=25)
        reset_entry = tk.Entry(root,font=('Helvetica', 16), width=5,validate="key", validatecommand=vcmd)
        reset_label = tk.Label(root, text="Set reset timer in (days):", font=("Helvetica", 16), width=20, height=2, bg=APP_BACKGROUND)
        checkpoint_entry = tk.Entry(root,font=('Helvetica', 16), width=5,validate="key", validatecommand=vcmd)
        checkpoint_label = tk.Label(root, text="Set goal interval in (passa points):", font=("Helvetica", 16), width=30, height=2, bg=APP_BACKGROUND)
        name_entry.pack()
        tk.Button(
            root,
            text="Create",
            font=("Helvetica", 8),
            width=15,
            height=2,
            command=lambda: create_passa(name_entry.get(), reset_entry.get(), checkpoint_entry.get()),
            bg=BUTTON_BACKGROUND,
        ).pack(pady=10)
        type_button = tk.Button(root, text=f"New Passa type: {tipe}", command=toggle_type, bg=BUTTON_BACKGROUND)
        type_button.pack(pady=10)
        reset_label.pack(pady=5)
        reset_entry.pack(pady=5)
        checkpoint_label.pack(pady=5)
        checkpoint_entry.pack(pady=5)
        tk.Button(
            root,
            text="Back to menu",
            command=main_meni,
            bg=BUTTON_BACKGROUND,
        ).pack( )

def options_menu():
    global tipe, type_button
    stop_speaker_animation()
    for widget in root.winfo_children():
        widget.destroy()
    tk.Label(root, text="Options", font=("Helvetica", 35), bg=APP_BACKGROUND).pack(pady=20)
    tk.Button(
        root,
        text=f"Dark mode: {'On' if settings['dark_mode'] else 'Off'}",
        command=toggle_dark_mode,
        bg=BUTTON_BACKGROUND,
        font=("Helvetica", 16),
        width=30,
        height=2,
    ).pack(pady=10)
    tk.Button(
        root,
        text=f"Confirm before reset: {'On' if settings['confirm_reset'] else 'Off'}",
        command=toggle_reset_confirmation,
        bg=BUTTON_BACKGROUND,
        font=("Helvetica", 16),
        width=30,
        height=2,
    ).pack(pady=10)
    type_button = tk.Button(
        root,
        text=f"New Passa type: {tipe}",
        command=toggle_type,
        bg=BUTTON_BACKGROUND,
        font=("Helvetica", 16),
        width=30,
        height=2,
    )
    type_button.pack(pady=10)
    tk.Button(
        root,
        text="Back to menu",
        command=main_meni,
        bg=BUTTON_BACKGROUND,
        font=("Helvetica", 16),
        width=30,
        height=2,
    ).pack(pady=10)


def toggle_dark_mode():
    settings["dark_mode"] = not settings["dark_mode"]
    apply_theme()
    save_settings()
    options_menu()


def toggle_reset_confirmation():
    settings["confirm_reset"] = not settings["confirm_reset"]
    save_settings()
    options_menu()


def stop_speaker_animation():
    global speaker_animation_id, speaker_typing
    if speaker_animation_id is not None:
        root.after_cancel(speaker_animation_id)
        speaker_animation_id = None
    speaker_typing = False

def create_passa(name,reset,checkpoint_interval): 
    global passas, index, type_button, tipe
    name = name.strip()
    if not name:
        messagebox.showwarning("Passa name", "Enter a name for the new Passa.", parent=root)
        return
    try:
        reset = int(reset) if reset else 0
        checkpoint_interval = int(checkpoint_interval) if checkpoint_interval else 0
    except ValueError:
        messagebox.showwarning(
            "Invalid number",
            "Reset timer and goal interval must be whole numbers.",
            parent=root,
        )
        return
    if reset < 0 or checkpoint_interval < 0:
        messagebox.showwarning(
            "Invalid number",
            "Reset timer and goal interval cannot be negative.",
            parent=root,
        )
        return
    passas.append(Passa(name, tipe, reset, checkpoint_interval))
    index = len(passas) - 1
    save_passas()
    start_passa()

def main_meni():
    global button, speaker_label, speaker_quote_label, speaker_images
    global speaker_idle_image, speaker_typing, speaker_animation_id
    stop_speaker_animation()
    for widget in root.winfo_children():
        widget.destroy()
    tk.Label(root, text="Passa Counter", font=("Helvetica", 35), bg=APP_BACKGROUND).pack(pady=10)

    button = tk.Button(root, text="Start", command=start_passa, bg=BUTTON_BACKGROUND)
    button.config(font=("Helvetica", 16), width=15, height=2)
    options = tk.Button(root, text="Options", command=options_menu, bg=BUTTON_BACKGROUND)
    options.config(font=("Helvetica", 16), width=15, height=2)
    quit_button = tk.Button(root, text="Quit", command=root.quit, bg=BUTTON_BACKGROUND)
    quit_button.config(font=("Helvetica", 16), width=15, height=2)
    button.pack()
    options.pack()
    quit_button.pack()

    def load_image(filename, size, crop=None):
        with Image.open(ASSET_DIR / filename) as image:
            image = image.convert("RGBA")
            if crop is not None:
                image = image.crop(crop)
            image.thumbnail(size, Image.Resampling.LANCZOS)
            return image

    def load_photo(filename, size, crop=None):
        return ImageTk.PhotoImage(load_image(filename, size, crop))

    def load_speaker_photo(filename, size, dialog_image, crop=None):
        image = load_image(filename, size, crop)
        dialog_offset_x = 420 - image.width
        dialog_offset_y = 312 - image.height
        overlap_width = max(0, min(image.width, dialog_image.width - dialog_offset_x))
        overlap_height = max(0, min(image.height, dialog_image.height - dialog_offset_y))
        if overlap_width and overlap_height:
            dialog_region = dialog_image.crop(
                (
                    dialog_offset_x,
                    dialog_offset_y,
                    dialog_offset_x + overlap_width,
                    dialog_offset_y + overlap_height,
                )
            )
            speaker_region = image.crop((0, 0, overlap_width, overlap_height))
            image.paste(
                Image.alpha_composite(dialog_region, speaker_region),
                (0, 0),
            )
        return ImageTk.PhotoImage(image)

    dialog_source = load_image("dialog.png", (360, 300))
    speaker_images = [
        load_speaker_photo("Gada1.png", (190, 220), dialog_source, (170, 4, 393, 266)),
        load_speaker_photo("Gada2.png", (190, 220), dialog_source, (380, 0, 1480, 1260)),
    ]
    speaker_idle_image = load_speaker_photo("Motywator.png", (190, 238), dialog_source)
    dialog_image = load_photo("dialog.png", (360, 300))
    speaker_typing = False
    speaker_animation_id = None

    dialog_label = tk.Label(root, image=dialog_image, borderwidth=0, bg=APP_BACKGROUND)
    dialog_label.image = dialog_image
    dialog_label.place(relx=0.85, rely=0.98, anchor="se")

    speaker_quote_label = tk.Label(
        root,
        text="",
        font=("Helvetica", 12, "bold"),
        fg="#111111",
        bg="#fff200",
        wraplength=165,
        justify="center",
    )
    speaker_quote_label.place(in_=dialog_label, relx=0.5, rely=0.47, anchor="center")

    speaker_label = tk.Label(root, image=speaker_idle_image, borderwidth=0, cursor="hand2", bg=APP_BACKGROUND)
    speaker_label.image = speaker_idle_image
    speaker_label.place(relx=1.0, rely=1.0, anchor="se")
    speaker_label.bind("<Button-1>", start_speaker_quote)
    speaker_quote_label.bind("<Button-1>", start_speaker_quote)


def start_speaker_quote(event=None):
    global speaker_typing
    
    if event is not None and event.widget not in (speaker_label, speaker_quote_label):
        return
    if speaker_typing or not speaker_images or not bullshit_quotes:
        return
    speaker_typing = True
    quote = random.choice(bullshit_quotes)
    speaker_quote_label.config(text="")
    type_speaker_quote(quote, 0)


def type_speaker_quote(quote, position):
    global speaker_animation_id, speaker_typing,change
    if change:
        change = False
        image = speaker_images[random.randint(0, len(speaker_images) - 1)]
        speaker_label.config(image=image)
        
    if position > len(quote):
        speaker_typing = False
        speaker_animation_id = None
        speaker_label.config(image=speaker_idle_image)
        speaker_label.image = speaker_idle_image
        return
    elif position == len(quote):
        speaker_typing = False
        speaker_animation_id = None
        speaker_label.config(image=speaker_idle_image)
        speaker_label.image = speaker_idle_image
        change = True
        return

    speaker_quote_label.config(text=quote[:position + 1])
    if random.randint(0,10) == 7:
        image = speaker_images[random.randint(0, len(speaker_images) - 1)]
        speaker_label.config(image=image)
        speaker_label.image = image
    speaker_animation_id = root.after(45, type_speaker_quote, quote, position + 1)

def update_bar(bar):
    if bar["value"] < 100:
        bar["value"] += 1
        root.after(10, update_bar, bar)
    else:
        bar.destroy()
        main_meni()
    

root = tk.Tk()
root.title("Passa Counter")
root.resizable(False, False)
root.attributes("-fullscreen", False)
root.iconbitmap(str(ASSET_DIR / "fire.ico"))
root.geometry("800x600")
load_settings()
load_passas()
style = ttk.Style()
style.theme_use("clam")
apply_theme()

Label(root, text="Passa Counter", font=("Helvetica", 35), bg=APP_BACKGROUND).pack(pady=10)

progress = ttk.Progressbar(
    root,
    length=400,
    mode="determinate",
    style="Fire.Horizontal.TProgressbar"
)
progress.pack(pady=20)

root.after(50, update_bar, progress)

root.mainloop()

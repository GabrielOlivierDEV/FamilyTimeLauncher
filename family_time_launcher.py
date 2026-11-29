import os
import json
import sys
from pathlib import Path
import customtkinter as ctk
import subprocess
from PIL import Image
from tkinter import filedialog, messagebox

SAVE_FILE = "save_data.json"
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS_DIR = BASE_DIR / "assets"
GAME_ICON_FILE = str(ASSETS_DIR / "icon.ico")
GAME_LOGO_FILE = str(ASSETS_DIR / "logo.png")

SELECT_GAME_PATH_MSG = "Select game path"
SELECT_ADD_EPISODE_MSG = "Select / Add Episode"
NO_GAME_SELECTED_MSG = "No game selected"
SELECT_BEFORE_LAUNCH_MSG = "Select or add an episode before launching."
NO_EPISODES_ADDED_MSG = "No episodes added."
ADD_PATH_MSG = "Add Path (.exe)"
REMOVE_PATH_MSG = "Remove"

episodes = {
    "paths" : [],
    "current_episode" : ""
    }

episode_window = None
episode_list_frame = None
app = None

def update_visual_list():
    if episode_list_frame is None or not episode_list_frame.winfo_exists():
        return

    for widget in episode_list_frame.winfo_children():
        widget.destroy()

    if not episodes["paths"]:
        ctk.CTkLabel(
            episode_list_frame,
            text=NO_EPISODES_ADDED_MSG,
            anchor="w",
        ).pack(fill="x", padx=10, pady=10)
        return

    for paths in episodes["paths"]:
        name = os.path.basename(paths)
        marker = "-> " if paths == episodes["current_episode"] else ". "
        episode_row = ctk.CTkFrame(episode_list_frame, fg_color="transparent")
        episode_row.pack(fill="x", padx=10, pady=5)

        ctk.CTkButton(
            episode_row,
            text=f"{marker}{name}\n{paths}",
            anchor="w",
            height=60,
            command=lambda path=paths: select_episode(path),
        ).pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            episode_row,
            text=REMOVE_PATH_MSG,
            width=80,
            height=60,
            command=lambda path=paths: remove_episode_path(path),
        ).pack(side="right", padx=(8, 0))


def select_episode(path):
    episodes["current_episode"] = path
    save_data_to_json()
    update_visual_list()


def add_build():
    path = filedialog.askopenfilename(
        title=SELECT_GAME_PATH_MSG,
        parent=episode_window,
        filetypes=[("Exe", "*.exe"), ("All files", "*.*")],
    )

    if not path:
        return

    episodes["paths"].append(path)

    if not episodes["current_episode"]:
        episodes["current_episode"] = path

    print("Current builds:", episodes)
    save_data_to_json()
    update_visual_list()


def open_episodes_window():
    global episode_window, episode_list_frame

    if episode_window is not None and episode_window.winfo_exists():
        episode_window.focus()
        return

    episode_window = ctk.CTkToplevel(app)
    episode_window.title(SELECT_ADD_EPISODE_MSG)
    episode_window.geometry("800x600")
    episode_window.iconbitmap(GAME_ICON_FILE)
    episode_window.attributes("-topmost", True)

    episode_window.transient(app)
    episode_window.grab_set()

    add_path_btn = ctk.CTkButton(
        episode_window,
        text=ADD_PATH_MSG,
        command=add_build,
        width=200,
        height=38,
    )
    add_path_btn.pack(pady=15)

    episode_list_frame = ctk.CTkScrollableFrame(
        episode_window,
        width=590,
        height=290,
    )
    episode_list_frame.pack(padx=20, pady=10, fill="both", expand=True)

    update_visual_list()


def open_game():
    path = episodes["current_episode"]
    if not path:
        messagebox.showwarning(NO_GAME_SELECTED_MSG, SELECT_BEFORE_LAUNCH_MSG)
        return

    subprocess.Popen(path)


def save_data_to_json():
    with open(SAVE_FILE, "w", encoding="utf-8") as file:
        json.dump(episodes, file, indent=4, ensure_ascii=False)


def open_save_data_from_json():
    if not os.path.exists(SAVE_FILE):
        return {"paths": [], "current_episode": ""}

    with open(SAVE_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        data = {"paths": data, "current_episode": data[0] if data else ""}

    if not isinstance(data, dict):
        raise ValueError(f"Invalid save data in {SAVE_FILE}: expected a list or object.")

    paths = data.get("paths", [])
    if not isinstance(paths, list) or not all(isinstance(path, str) for path in paths):
        raise ValueError(f"Invalid episode paths in {SAVE_FILE}.")

    current_episode = data.get("current_episode", "")
    if not isinstance(current_episode, str) or current_episode not in paths:
        current_episode = paths[0] if paths else ""

    return {"paths": paths, "current_episode": current_episode}


def remove_episode_path(path):
    if path in episodes["paths"]:
        episodes["paths"].remove(path)

    if path == episodes["current_episode"] and path not in episodes["paths"]:
        episodes["current_episode"] = episodes["paths"][0] if episodes["paths"] else ""

    save_data_to_json()
    update_visual_list()


def main():
    global app, episodes

    DEFAULT_WINDOW_SIZE = '1280x720'
    BACKGROUND_FILE = ASSETS_DIR / "background.jpg"
    PLAY_BUTTON_FILE = ASSETS_DIR / "play_button.png"
    SELECT_PATH_FILE = ASSETS_DIR / "select_path.png"
    GAME_TITLE = 'Family Time Launcher'

    ctk.set_appearance_mode('dark')

    app = ctk.CTk()
    app.title(GAME_TITLE)
    app.geometry(DEFAULT_WINDOW_SIZE)
    app.resizable(False, False)

    background = Image.open(BACKGROUND_FILE).convert("RGBA").resize((1280, 720))
    logo = Image.open(GAME_LOGO_FILE).convert("RGBA").resize((245, 164))
    background.alpha_composite(logo, dest=(1000, 10))

    background_image = ctk.CTkImage(background, size=(1280,720))
    background_label = ctk.CTkLabel(app, image=background_image, bg_color="black", text=None)
    background_label.place(x=0, y=0)

    play_img = ctk.CTkImage(Image.open(PLAY_BUTTON_FILE), size=(500, 100))
    play_button = ctk.CTkButton(app, text=None, image=play_img, width=500, height=100, fg_color="transparent", command=open_game)
    play_button.place(relx=0.25, y=580, anchor="n")

    select_episode_img = ctk.CTkImage(Image.open(SELECT_PATH_FILE), size=(500, 100))
    select_episode_button = ctk.CTkButton(app, text=None, image=select_episode_img, width=500, height=100, fg_color="transparent", command=open_episodes_window)
    select_episode_button.place(relx=0.75, y=580, anchor="n")

    episodes = open_save_data_from_json()
    app.iconbitmap(GAME_ICON_FILE)
    app.mainloop()


if __name__ == "__main__":
    main()





import os
import json
import sys
from pathlib import Path
import customtkinter as ctk
import subprocess
from PIL import Image
from tkinter import filedialog

SAVE_FILE = "save_data.json"
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSETS_DIR = BASE_DIR / "assets"
GAME_ICON_FILE = str(ASSETS_DIR / "icon.ico")
MSG_BOX_DEFAULT_RESOLUTION = "420x170"


SELECT_GAME_PATH_TXT = "Select game path"
SELECT_ADD_EPISODE_TXT = "Select / Add Episode"
NO_GAME_SELECTED_TXT = "No game selected"
SELECT_BEFORE_LAUNCH_TXT = "Select or add an episode before launching."
NO_EPISODES_ADDED_TXT = "No episodes added."
ADD_PATH_TXT = "Add Path (.exe)"
REMOVE_PATH_TXT = "Remove"
UNRECOGNIZED_FILENAME_TXT = "Unrecognized file name"
NOT_FAMILYTIMEEXE_TXT = "You selected a file that isn't named 'FamilyTime.exe'. If you meant to pick the game executable, please check your selection."
USE_ANYWAY_TXT = "Use anyway"
CANCEL_TXT = "Cancel"
OK_TXT = "Ok"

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
            text=NO_EPISODES_ADDED_TXT,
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
            text=REMOVE_PATH_TXT,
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
        title=SELECT_GAME_PATH_TXT,
        parent=episode_window,
        filetypes=[("Exe", "*.exe"), ("All files", "*.*")],
    )

    if not path:
        return

    file_name = path.lower().split("/")
    file_name = file_name[-1]
    if file_name != "familytime.exe":
        if not confirm_unexpected_executable(episode_window, file_name):
            return

    episodes["paths"].append(path)

    if not episodes["current_episode"]:
        episodes["current_episode"] = path

    print("Current builds:", episodes)
    save_data_to_json()
    update_visual_list()


def open_episodes_window():
    global episode_window, episode_list_frame
    EPISODE_WINDOW_RESOLUTION = "800x600"

    if episode_window is not None and episode_window.winfo_exists():
        episode_window.focus()
        return

    episode_window = ctk.CTkToplevel(app)
    episode_window.title(SELECT_ADD_EPISODE_TXT)
    episode_window.geometry(EPISODE_WINDOW_RESOLUTION)
    episode_window.iconbitmap(GAME_ICON_FILE)
    episode_window.attributes("-topmost", True)

    episode_window.transient(app)
    episode_window.grab_set()

    add_path_btn = ctk.CTkButton(
        episode_window,
        text=ADD_PATH_TXT,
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
        no_game_selected(app)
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


def confirm_unexpected_executable(parent, filename: str) -> bool:
    result = {"confirmed": False}

    dialog = ctk.CTkToplevel(parent)
    dialog.title(UNRECOGNIZED_FILENAME_TXT)
    dialog.iconbitmap(GAME_ICON_FILE)
    dialog.geometry(MSG_BOX_DEFAULT_RESOLUTION)
    dialog.resizable(False, False)

    dialog.transient(parent)
    dialog.attributes("-topmost", True)
    dialog.grab_set()

    parent.update_idletasks()
    x = parent.winfo_x() + (parent.winfo_width() // 2) - 210
    y = parent.winfo_y() + (parent.winfo_height() // 2) - 85
    dialog.geometry(f"+{x}+{y}")

    label = ctk.CTkLabel(
        dialog,
        text=f'"{filename}" {NOT_FAMILYTIMEEXE_TXT}',
        wraplength=380,
        justify="center",
    )
    label.pack(padx=20, pady=(24, 20))

    def on_confirm():
        result["confirmed"] = True
        dialog.destroy()

    def on_cancel():
        dialog.destroy()

    btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
    btn_frame.pack(pady=(0, 16))

    btn_use = ctk.CTkButton(btn_frame, text=USE_ANYWAY_TXT, command=on_confirm, width=120)
    btn_use.pack(side="left", padx=8)

    btn_cancel = ctk.CTkButton(
        btn_frame,
        text=CANCEL_TXT,
        command=on_cancel,
        width=120,
        fg_color="transparent",
        border_width=1,
    )
    btn_cancel.pack(side="left", padx=8)

    dialog.protocol("WM_DELETE_WINDOW", on_cancel)

    parent.wait_window(dialog)
    return result["confirmed"]


def no_game_selected(parent) -> bool:
    dialog = ctk.CTkToplevel(parent)
    dialog.title(NO_GAME_SELECTED_TXT)
    dialog.iconbitmap(GAME_ICON_FILE)
    dialog.geometry(MSG_BOX_DEFAULT_RESOLUTION)
    dialog.resizable(False, False)

    dialog.transient(parent)
    dialog.attributes("-topmost", True)
    dialog.grab_set()

    parent.update_idletasks()
    x = parent.winfo_x() + (parent.winfo_width() // 2) - 210
    y = parent.winfo_y() + (parent.winfo_height() // 2) - 85
    dialog.geometry(f"+{x}+{y}")

    label = ctk.CTkLabel(
        dialog,
        text=SELECT_BEFORE_LAUNCH_TXT,
        wraplength=380,
        justify="center",
    )
    label.pack(padx=20, pady=(24, 20))

    def on_confirm():
        dialog.destroy()

    btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
    btn_frame.pack(pady=(20, 16))

    btn_ok = ctk.CTkButton(btn_frame, text=OK_TXT, command=on_confirm, width=120)
    btn_ok.pack(side="top", padx=8)

    parent.wait_window(dialog)


def main():
    global app, episodes

    DEFAULT_WINDOW_SIZE = '1280x720'
    BACKGROUND_FILE = ASSETS_DIR / "background.jpg"
    PLAY_BUTTON_FILE = ASSETS_DIR / "play_button.png"
    SELECT_PATH_FILE = ASSETS_DIR / "select_path.png"
    GAME_LOGO_FILE = ASSETS_DIR / "logo.png"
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





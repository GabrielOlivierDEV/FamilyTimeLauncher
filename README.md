# Family Time Launcher (Unofficial)

Family Time Launcher is a fan-made launcher for organizing and opening different installations/builds of the **Family Time** game on Windows! :)

> This project is not affiliated with **sgthale**. Game files are not included in this repository and must be obtained through the developer's official channels.

## Features

- Keep multiple game builds in a single list.
- Choose which episode/build will be launched.
- Remove entries you no longer want to use.
- Remember the last selected episode between runs.

## Requirements

- Windows
- Python 3.10 or newer recommended
- A `.exe` executable from a game version
- Python dependencies: `customtkinter`, `Pillow`, and `pyinstaller`

## Run from Source

1. Install Python on Windows and select **Add Python to PATH** during installation.
2. Open Command Prompt or PowerShell in the project folder.

3. Install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install customtkinter pillow pyinstaller
```

4. Start the launcher:

```powershell
python family_time_launcher.py
```

## How to Use

1. Click the right-hand button to open the **Select / Add Episode** window.
2. Click **Add Path (.exe)** and select the executable file for a game build.
3. Repeat the process to add the other builds you want.
4. Click an entry in the list to select it.
   - `->` indicates the currently selected episode/build.
5. Close the episode window and click the **PLAY** button to open the selected executable.
6. Use the **Remove** button next to an entry to remove it from the list.

If the Play button is pressed without a selected episode, the launcher will display a warning.

## Configuration File

Saved episodes are stored in `save_data.json`, in the folder from which the program is run.

Example structure:

```json
{
    "paths": [
        "C:/Games/Family Time/Family_Time_Ep_4/FamilyTime.exe"
    ],
    "current_episode": "C:/Games/Family Time/Family_Time_Ep_4/FamilyTime.exe"
}
```

There is no need to edit this file manually. Use the launcher interface to add, select, and remove episodes.

> When sharing the project or a configuration, check whether `save_data.json` contains local paths that you want to keep private.

## Build the Executable on Windows

With the dependencies installed, run:

```bat
build_windows.bat
```

The script cleans previous builds and generates the program with PyInstaller in the folder:

```text
dist\FamilyTimeLauncher\
```

The main executable will be:

```text
dist\FamilyTimeLauncher\FamilyTimeLauncher.exe
```

To distribute the program, send the entire `dist\FamilyTimeLauncher` folder, not only the `.exe` file. The files in `assets` are required for the interface.

## Troubleshooting

### No episodes appear in the list

Add the executable again with **Add Path (.exe)**.

### The game does not open

- Confirm that the selected path still exists.
- Confirm that you selected the correct `.exe`.
- Run the game's `.exe` directly to verify that the game itself works.
- If the game folder or name has been moved or renamed, add the new path.

### The interface fails to start

Confirm that all dependencies are installed and that the project is being run from the folder containing `family_time_launcher.py` and `assets`.

```powershell
python -m pip install customtkinter pillow
python family_time_launcher.py
```

## Support the Original Game

Please support sgthale's amazing work through the official channels, such as [Steam](https://store.steampowered.com/app/5072600/Family_Time/), [Patreon](https://www.patreon.com/cw/sgthale), and [itch.io](https://sgthale.itch.io/family-time).

## About the Project

This project was created to organize different builds of Family Time and as an experiment in building a graphical interface with Python (It's my first time using customtkinter).

## Note on antivirus false positives

The Windows executable (`FamilyTimeLauncher.exe`) is packaged with **PyInstaller** (`--onedir`, without UPX) and is **not digitally code-signed**. Because of this, some antivirus engines or heuristic scanners may flag it as a false positive.

To verify the file is authentic and unmodified:
- All releases are built automatically via **GitHub Actions** directly from this repository's public source code.
- Each release includes a `SHA256SUMS.txt` file. You can verify the `.zip` hash in PowerShell with:
>   ```powershell
>   Get-FileHash .\FamilyTimeLauncher-windows.zip -Algorithm SHA256
>   ```
- If you prefer not to run the `.exe`, you can run the launcher directly from source using Python and the dependencies listed in `requirements.txt`.

## License

The launcher code is licensed under the **MIT License**.

All names, images, and other Family Time assets belong to sgthale and are protected by their respective copyrights. Assets used by this project DO NOT become free software under the MIT License.

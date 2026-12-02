(format) dd/mm - changes

--- Vlad ---
5/11 (to 12/11) - added a basic file structure for the UI
------


--Patrick--
12/11 - now able to calculate shoping total, Made a start on weekly calculation
---------


--Adam--
26/11 - Addition of SQL tools.
---------


--Vlad--
02/12 - Added auth page, landing page, workspace page and reformatted the gui structure.
---------
## Installing Miserly

### Linux and Windows

The desktop bundle includes Python and Qt. Keep its `_internal` folder next to
the executable. Unpack it in a permanent location before creating a shortcut.

| Platform | Start the bundled app | Create an app-menu shortcut |
| --- | --- | --- |
| Linux | `./Miserly` | `./Miserly --install-shortcut` |
| Windows | Run `Miserly.exe` | In PowerShell, run `.\Miserly.exe --install-shortcut` |

If you already run the source copy, install its shortcut with
`.venv/bin/python main_gui.py --install-shortcut` on Linux or
`.\.venv\Scripts\python.exe main_gui.py --install-shortcut` on Windows.
That shortcut opens your existing project database.

To build a bundle on the target operating system, use a Python 3.14 environment
and run:

```sh
python -m pip install -r packaging/requirements-desktop.txt
python packaging/build_desktop.py
```

The output is `dist/Miserly/`. The GitHub Actions workflow **Build Miserly desktop
bundles** can build both targets on their respective runners. For Linux,
build on the oldest distribution you intend to support and test on each target.
The local build inherits the build host's system-library requirements.

Installed builds create their own local database. The usual desktop locations
are `~/.local/share/Miserly/SpendingApp.db` on Linux and
`%LOCALAPPDATA%\Miserly\SpendingApp.db` on Windows. To move existing records,
close both apps and copy your project database to the installed app's data
folder before its first run. Builds contain no personal database and data
does not sync between devices.

### Android

Use a Linux or macOS build host with the JDK, Android SDK/NDK and matching
Android PySide6 and Shiboken wheels described in the
[Qt Android deployment guide](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-android-deploy.html).
Stage the source with `python packaging/stage_mobile.py android`, then run the
following from `build/mobile-android` with the deployment tools available on
your PATH:

```sh
pyside6-android-deploy --init --name Miserly \
  --wheel-pyside /absolute/path/to/PySide6-android.whl \
  --wheel-shiboken /absolute/path/to/shiboken6-android.whl \
  --sdk-path /absolute/path/to/sdk --ndk-path /absolute/path/to/ndk
```

Set `icon = ui/assets/miserly.png` under `[app]` in the generated
`pysidedeploy.spec`, then run `pyside6-android-deploy --config-file pysidedeploy.spec`.
The debug build produces an APK for testing. Installing it adds Miserly to the
Android app launcher. Use a device or emulator that matches the wheel architecture.

### iOS

Use a Mac with full Xcode and compatible iOS PySide6 and Shiboken wheels.
Follow the [Qt iOS deployment guide](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-ios-deploy.html)
to select simulator or device wheels. Stage the source with
`python packaging/stage_mobile.py ios`, then run from `build/mobile-ios`:

```sh
pyside6-ios-deploy main.py --name Miserly \
  --wheel-pyside /absolute/path/to/PySide6-ios.whl \
  --wheel-shiboken /absolute/path/to/shiboken6-ios.whl
```

Open the generated project in Xcode and use `ui/assets/miserly-ios.png` for the
AppIcon asset. A physical iPhone build needs an Apple signing team and your
own bundle identifier. Installing the signed build adds a Home Screen icon.

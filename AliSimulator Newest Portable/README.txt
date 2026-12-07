AliSimulator - newest firmware portable package
================================================

Windows 10/11 quick start
-------------------------
1. Extract the entire package to a normal writable folder (not inside the ZIP).
2. Install Python 3.10 or newer from https://www.python.org/downloads/windows/.
   Enable Tcl/Tk and the Python launcher in the installer. Python must be
   installed separately; it is not bundled here.
3. Double-click "Start Simulator.bat". It checks Python, Tkinter, firmware
   and its sidecar, creates .venv, and installs missing Python packages on the
   first run. Internet access is needed for the first package installation.
4. The TV window opens with dumps\newest.abs. Leave JSON and IR set to Auto:
   the adjacent newest.abs.json provides the NEC remote key profile.

If startup fails, read the message in the console. If Python or Tk was changed
since setup, close the app, delete this folder's .venv, and launch again.
Use Browse to select another firmware; it may need a different sidecar.

Remote
------
Use the on-screen remote or keyboard: arrows move, Enter is OK, Escape is
EXIT, M is MENU, digits send digits, and F1-F4 send colour keys. The default
firmware's profile maps 34 distinct keys; TV/R, RECALL, PG+/PG- and SUBT are
not mapped, and pressing them reports an error rather than sending another key.
Allow the firmware time to boot before sending keys.

Verification and limitations
----------------------------
The packaged simulator and exact firmware were tested headlessly: all 34
mapped keys decoded, and the four main menus plus 12 submenu pages were opened
using remote input. The Windows launcher and Tk GUI were not run in the test
environment. Not every setting, scan or operation was verified. The firmware
reported flash JEDEC and network initialization failures, and the headless
Wi-Fi scan failed; USB transfers, channel data and physical hardware have not
been verified. Do not assume this image is safe to flash to hardware.

Optional test from this folder after running the launcher once:
    .venv\Scripts\python.exe -m unittest discover -s tests -v
The tests run the firmware and take several minutes on slower machines.

Contents
--------
src\           Simulator source and device models
dumps\         Default firmware and its remote profile, plus original dumps
sidecars\      Original optional sidecar profiles
requirements.txt
Start Simulator.bat


TV GUI boot/display fixes
------------------------
CPU-drawn screens (including newest.abs) are polled every 0.5 seconds,
independent of the estimated instruction count. The newest firmware boot
completion message now changes the status to application running.
Tk settings are copied on the UI thread; emulation never reads Tk variables.
Frames use Pillow ImageTk, and display/worker errors are reported instead of
silently leaving the initial booting screen. Check the terminal for tracebacks.
Use Family: Auto (or C3503) with newest.abs. Initial firmware delays still
apply; a No Signal screen is expected until channels have been scanned.
Windows native timing and the live Windows Tk GUI still require local testing.

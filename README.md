# AliSimulator

The portable simulator was extracted into `alisim portable 3/`. The user-supplied
`newest.abs` and its adjacent `newest.abs.json` are in the repository root.
The sidecar supplies a standard NEC remote profile to the simulator; its five
core keys were verified in emulation. Other keys remain hypotheses.

## Run

Install Python 3.10+ with Tk, then from the repository root:

```sh
python -m pip install -r "alisim portable 3/requirements.txt"
python "alisim portable 3/src/tv_gui.py"
```

The TV GUI defaults to `newest.abs` regardless of the working directory (if it
exists); another image can still be supplied as an argument. On Windows,
`alisim portable 3\run_newest.bat` also sets up dependencies and starts it.
Select
Auto for JSON and IR so the adjacent sidecar is loaded. The bundled
`run_hw102.bat` instead starts a different, older firmware image.

## Headless test

```sh
python "alisim portable 3/tests/test_newest.py"
python "alisim portable 3/tests/test_newest_menus.py"
python -m unittest discover -s "alisim portable 3/tests" -v
```

For `newest.abs`, all 34 mapped remote codes were decoded in headless
emulation, and the main menu and 12 submenu pages were opened using the remote.
This does not prove all operations work. The firmware reports failed flash JEDEC
and network initialization, continuing with factory defaults and no channels.
See `alisim portable 3/notes/newest_test/RESULTS.md` for coverage, screenshots,
and limitations. No physical hardware was tested; do not treat the simulator
sidecar as proof the image is safe to flash.

## Self-contained Windows package

`AliSimulator Newest Portable/` contains the updated simulator, firmware,
remote profile and `Start Simulator.bat`. Extract or copy the whole folder;
see its `README.txt` for setup and test limitations.

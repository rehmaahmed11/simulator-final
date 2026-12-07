# newest.abs remote and menu test

Headless Unicorn simulation, with the adjacent `newest.abs.json` automatically
loaded and NEC IR selected. No physical receiver or remote was used. Screens
in this folder are captures from the simulator, not photographs.

- All 34 distinct mapped remote keys produced the expected decoded key log in
  the firmware, including the digits and colour keys (TEXT appears as TTX).
  ENTER and BACK are aliases. The unmapped TV/R, RECALL, PAGE+/-, and SUBTITLE
  are rejected rather than silently sending a different key. This confirms
  decoding, not the effect of every button in every firmware state.
- MENU, DOWN, OK and EXIT navigated all four main pages. The test opened the
  three Installation pages (Satellite Search, TP List, DiSEqC/LNB), the Edit
  Channels, Favorites and Sort Channels pages, all four Network Tools pages,
  and both USB pages. Tests compare the rendered title strip of each page and
  check each navigation key was decoded. Captures are in this folder.
- FTA filter edit mode was opened during exploration. Delete All Channels,
  Factory Reset, scan, edits, persistence, backup/restore and firmware upgrade
  were not functionally verified. Empty channel data prevented meaningful
  channel editing/sorting tests. Page access does not prove every option works.
- The firmware reported failed flash JEDEC and network initialization. WiFi
  scan failed (no adapter/stack); IP showed no bound driver; USB pages reported
  no USB storage transport. Tuner reception, network operations and USB file
  operations were not verified. The GUI normally attaches a simulated USB
  stick, but this headless test did not attach one.

Run `python "alisim portable 3/tests/test_newest_menus.py"` and
`python "alisim portable 3/tests/test_newest.py"` from the repository root.

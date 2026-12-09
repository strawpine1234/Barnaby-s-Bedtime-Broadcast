@echo off
rem Walk around the grey Tape 1 alley (tests/alley_roam). Godot sits next to this project's folder.
start "" "%~dp0..\Godot_v4.7.2-stable_win64.exe" --path "%~dp0." res://tests/alley_roam/alley_roam.tscn

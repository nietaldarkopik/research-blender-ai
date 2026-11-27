@echo off
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup --python "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\build_shots.py" > "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\build.log" 2>&1
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup --python "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\prev.py" > "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\prev.log" 2>&1
echo DONE> "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\build_prev.done"

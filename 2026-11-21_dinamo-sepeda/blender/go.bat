@echo off
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup --python "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\build_shots.py" > "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\build2.log" 2>&1
start "" /b "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\worker.py" 0 725 1
start "" /b "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" "C:\Videos\FaktaUnik\2026-11-21_dinamo-sepeda\blender\worker.py" 726 1451 2

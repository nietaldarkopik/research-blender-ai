@echo off
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup --python "C:\Videos\FaktaUnik\2026-11-19_rem-cakram-berlubang\blender\build_shots.py" > "C:\Videos\FaktaUnik\2026-11-19_rem-cakram-berlubang\blender\build.log" 2>&1
start "" /b "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" "C:\Videos\FaktaUnik\2026-11-19_rem-cakram-berlubang\blender\worker.py" 0 634 1
start "" /b "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" "C:\Videos\FaktaUnik\2026-11-19_rem-cakram-berlubang\blender\worker.py" 635 1268 2

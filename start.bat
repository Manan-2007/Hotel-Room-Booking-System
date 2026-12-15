@echo off
rem Starts the Sagewood website and opens it in your browser as soon as it is ready.
rem Double-click this file on Windows. Close the window (or press Ctrl+C) to stop it.

cd /d "%~dp0"
set "URL=http://localhost:8081/hotel/"

rem already running? just open it
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -Uri '%URL%' -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }"
if %errorlevel%==0 (
    echo Sagewood is already running.
    start "" "%URL%"
    exit /b 0
)

if not exist "src\main\resources\db.properties" (
    echo First copy src\main\resources\db.properties.example to db.properties and put your MySQL password in it.
    echo See "Quick start" in README.md.
    pause
    exit /b 1
)

rem wait in the background until the site answers, then open the browser (gives up after 3 minutes)
start "" /b powershell -NoProfile -WindowStyle Hidden -Command ^
  "for ($i = 0; $i -lt 180; $i++) { try { Invoke-WebRequest -UseBasicParsing -Uri '%URL%' -TimeoutSec 2 | Out-Null; Start-Process '%URL%'; break } catch { Start-Sleep -Seconds 1 } }"

echo Starting Sagewood (the first run downloads Maven and Tomcat, so it takes a minute)...
call mvnw.cmd package -DskipTests cargo:run
pause

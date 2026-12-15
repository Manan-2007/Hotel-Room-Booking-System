#!/usr/bin/env bash
# Starts the Sagewood website and opens it in your browser as soon as it is ready.
#   ./start.sh            (Mac / Linux)        Stop it with Ctrl+C.
# Windows: double-click start.bat instead.

cd "$(dirname "$0")" || exit 1
URL="http://localhost:8081/hotel/"

open_browser() {
    if command -v open >/dev/null 2>&1; then open "$1"          # macOS
    elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$1" # Linux
    else echo "Open $1 in your browser."; fi
}

# already running? just open it
if curl -s -o /dev/null "$URL"; then
    echo "Sagewood is already running."
    open_browser "$URL"
    exit 0
fi

if [ ! -f src/main/resources/db.properties ]; then
    echo "First copy src/main/resources/db.properties.example to db.properties and put your MySQL password in it."
    echo "(See 'Quick start' in README.md.)"
    exit 1
fi

# wait in the background until the site answers, then open the browser (gives up after 3 minutes)
(
    for _ in $(seq 1 180); do
        if curl -s -o /dev/null "$URL"; then
            echo ""
            echo ">> Sagewood is ready: $URL"
            open_browser "$URL"
            exit 0
        fi
        sleep 1
    done
    echo ">> The website did not start within 3 minutes. Check the messages above."
) &

echo "Starting Sagewood (the first run downloads Maven and Tomcat, so it takes a minute)..."
./mvnw package -DskipTests cargo:run

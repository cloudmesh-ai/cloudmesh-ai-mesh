#!/bin/bash

# Check if Docker is responding. If not, open the Docker macOS Application.
if ! docker info >/dev/null 2>&1; then
    echo "Docker is not running. Launching Docker Desktop..."
    open -a Docker

    # Optional: Wait until Docker is fully active before continuing
    echo -n "Waiting for Docker to start..."
    until docker info >/dev/null 2>&1; do
        echo -n "."
        sleep 1
    done
    echo "\nDocker is ready!"
else
    echo "Docker is already running."
fi

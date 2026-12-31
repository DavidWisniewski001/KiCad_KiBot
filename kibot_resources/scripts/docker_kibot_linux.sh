#!/bin/sh
# Opens a shell in the KiBot container with only this project folder available.
# Set KIBOT_IMAGE to use another image, for example one pinned to a digest.

VERSION=10
while getopts "v:" opt; do
    case "$opt" in
        v) VERSION="$OPTARG" ;;
        *) echo "Usage: $0 [-v 8|9|10]" >&2; exit 1 ;;
    esac
done

case "$VERSION" in
    8|9|10) ;;
    *) echo "Unsupported version: $VERSION" >&2; exit 1 ;;
esac

IMAGE="${KIBOT_IMAGE:-ghcr.io/inti-cmnb/kicad${VERSION}_auto_full:dev}"
PROJECT=$(cd "$(dirname "$0")/../.." && pwd) || exit 1

# Runs as you, so files made in the container belong to you.
# Port 8000 is published to this computer only, not to your network.
exec docker run --rm -it \
    --user "$(id -u):$(id -g)" \
    --env NO_AT_BRIDGE=1 \
    --env HOME=/tmp/kibot_home \
    --volume="/etc/group:/etc/group:ro" \
    --volume="/etc/passwd:/etc/passwd:ro" \
    --volume="$PROJECT:/project:rw" \
    --workdir=/project \
    -p 127.0.0.1:8000:8000 \
    --entrypoint /bin/bash \
    "$IMAGE" -c 'mkdir -p "$HOME" && exec bash'

#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$SCRIPT_DIR/../data"

mkdir -p "$DATA_DIR"

echo "Downloading Der Zauberberg (Thomas Mann) from Project Gutenberg..."

curl -fSL "https://www.gutenberg.org/cache/epub/65661/pg65661.txt" -o "$DATA_DIR/zauberberg01.txt"
echo "  Downloaded: zauberberg01.txt"

curl -fSL "https://www.gutenberg.org/cache/epub/65662/pg65662.txt" -o "$DATA_DIR/zauberberg02.txt"
echo "  Downloaded: zauberberg02.txt"

echo "Done. Files saved to $DATA_DIR"

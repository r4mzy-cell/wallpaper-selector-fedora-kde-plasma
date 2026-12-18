#!/usr/bin/env bash
# generate-thumbs.sh - Ekstrak frame pertama dari video untuk thumbnail
# EDIT VIDEO_BASE di bawah atau set env var: export VIDEO_BASE="$HOME/Videos/wallpaper"
# Default: ~/Videos/wallpaper (override dengan env var VIDEO_BASE)

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THUMBS_DIR="$PROJECT_DIR/thumbs"
VIDEO_BASE="${VIDEO_BASE:-$HOME/Videos/wallpaper}"  # Default portable, bisa di-override via env

mkdir -p "$THUMBS_DIR"

# Daftar video (harus cocok dengan index.html)
# FORMAT: ["nama-thumbnail.jpg"]="nama-file-video.mp4"
declare -A VIDEOS=(
    ["91562-629172467_medium.jpg"]="91562-629172467_medium.mp4"
    ["257749_medium.jpg"]="257749_medium.mp4"
    ["a-galaxy-within.jpg"]="a-galaxy-within.3840x2160.mp4"
    ["anime-girl-black-void.jpg"]="anime-girl-black-void-moewalls-com.mp4"
    ["blue-dragon-logo.jpg"]="blue-dragon-logo.3840x2160.mp4"
    ["celestial-veil.jpg"]="celestial-veil.3840x2160.mp4"
    ["fallen-knight.jpg"]="fallen-knight-blossom-field.3840x2160.mp4"
    ["faust-limbus-company.jpg"]="faust-limbus-company.3840x2160.mp4"
    ["gamer-eye-purple-neon.jpg"]="gamer-eye-purple-neon-moewalls-com.mp4"
    ["mahoraga-wheel.jpg"]="mahoraga-wheel-of-adaptation.1920x1080.mp4"
    ["nemvira-black-hole.jpg"]="nemvira-black-hole-moewalls-com.mp4"
    ["phantom-blade-zero.jpg"]="phantom-blade-zero-heart-lake.3840x2160.mp4"
    ["rotating-black-hole.jpg"]="rotating-black-hole.1920x1080.mp4"
    ["samurai-spirit.jpg"]="samurai-spirit-under-the-moon.3840x2160.mp4"
    ["silver-dragon.jpg"]="silver-dragon.3840x2160.mp4"
    ["vagabon-miyamoto.jpg"]="vagabon-miyamoto-musashi.1920x1080.mp4"
)

echo "🔧 Generating thumbnails di $THUMBS_DIR..."
echo "📹 Video source: $VIDEO_BASE"
echo

for thumb_name in "${!VIDEOS[@]}"; do
    video_file="${VIDEOS[$thumb_name]}"
    video_path="$VIDEO_BASE/$video_file"
    thumb_path="$THUMBS_DIR/$thumb_name"

    if [[ -f "$thumb_path" ]]; then
        echo "⏭  $thumb_name sudah ada, skip"
        continue
    fi

    if [[ ! -f "$video_path" ]]; then
        echo "⚠️  Video tidak ditemukan: $video_path"
        continue
    fi

    echo "🎬 Extracting $thumb_name dari $video_file..."
    ffmpeg -y -hide_banner -loglevel error \
        -i "$video_path" \
        -ss 00:00:01 -vframes 1 \
        -vf "scale=480:-1:flags=lanczos" \
        "$thumb_path"

    if [[ -f "$thumb_path" ]]; then
        echo "✅  Created $thumb_name"
    else
        echo "❌  Gagal membuat $thumb_name"
    fi
done

echo
echo "🎉 Done! Thumbnails ready di $THUMBS_DIR"
ls -la "$THUMBS_DIR"
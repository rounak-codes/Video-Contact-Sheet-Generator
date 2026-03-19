import subprocess
import os
import sys
import tempfile

# ----------------------------
# CONFIG
# ----------------------------
GRID = "5x5"
WIDTH = "1800"
FONT = "C:/Windows/Fonts/arial.ttf"

TEMPLATE_DEFAULT = "template.txt"
TEMPLATE_MKV = "template_mkv.txt"

OUTPUT_SUFFIX = "_preview.jpg"

VIDEO_EXTENSIONS = (".mp4", ".mkv", ".avi", ".wmv", ".mov")

# ----------------------------
# INPUT
# ----------------------------
path = input("Enter file or folder path: ").strip().strip('"')

if not os.path.exists(path):
    print("❌ Path not found")
    sys.exit(1)

# ----------------------------
# COLLECT FILES
# ----------------------------
files = []

if os.path.isfile(path):
    files.append(path)
else:
    for root, _, filenames in os.walk(path):
        for f in filenames:
            if f.lower().endswith(VIDEO_EXTENSIONS):
                files.append(os.path.join(root, f))

if not files:
    print("❌ No video files found")
    sys.exit(1)

print(f"\nFound {len(files)} file(s)\n")

# ----------------------------
# PROCESS
# ----------------------------
for file in files:
    ext = os.path.splitext(file)[1].lower()
    base_name = os.path.splitext(os.path.basename(file))[0]

    # ----------------------------
    # PREVIEW FOLDER
    # ----------------------------
    preview_dir = os.path.join(os.path.dirname(file), "previews")
    os.makedirs(preview_dir, exist_ok=True)

    output = os.path.join(preview_dir, base_name + OUTPUT_SUFFIX)

    # ----------------------------
    # SKIP EXISTING
    # ----------------------------
    if os.path.exists(output):
        print(f"⏭️ Skipping (already exists): {output}\n")
        continue

    print(f"Processing: {file}")

    temp_file = None
    input_for_vcsi = file

    try:
        # ------------------------
        # REMUX IF MKV
        # ------------------------
        if ext == ".mkv":
            temp_dir = tempfile.gettempdir()
            temp_file = os.path.join(temp_dir, base_name + ".mp4")

            print("🔄 Remuxing MKV → MP4...")

            remux_cmd = [
                "ffmpeg", "-y",
                "-i", file,
                "-c", "copy",
                "-map", "0",
                "-ignore_unknown",
                temp_file
            ]

            subprocess.run(remux_cmd, check=True)
            input_for_vcsi = temp_file

            template_to_use = TEMPLATE_MKV
        else:
            template_to_use = TEMPLATE_DEFAULT

        # ------------------------
        # RUN VCSI
        # ------------------------
        vcsi_cmd = [
            "vcsi",
            input_for_vcsi,
            "-g", GRID,
            "-t",
            "--metadata-position", "top",
            "--metadata-font-size", "20",
            "--timestamp-font-size", "14",
            "--metadata-font", FONT,
            "--timestamp-font", FONT,
            "--template", template_to_use,
            "-w", WIDTH,
            "--grid-spacing", "8",
            "--quality", "95",
            "-o", output
        ]

        subprocess.run(vcsi_cmd, check=True)

        print(f"✅ Saved: {output}")

    except subprocess.CalledProcessError:
        print(f"❌ Failed: {file}")

    finally:
        # ------------------------
        # CLEANUP TEMP FILE
        # ------------------------
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
            print("🧹 Temp file deleted")

    print()

print("Done.")
import json
import os
import subprocess
import time
import sys

REPO = "Chandan8952/blender-cloud-renderer"
WORKFLOW = "render_3d.yml"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "downloaded_renders")
os.makedirs(OUT_DIR, exist_ok=True)

def run_cmd(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=BASE_DIR)
    return p.stdout.strip(), p.stderr.strip(), p.returncode

print("=== [1/4] Syncing local scripts with GitHub Repo ===")
run_cmd(["git", "add", "."])
run_cmd(["git", "commit", "-m", "Update Blender 3D scripts & workflow"])
run_cmd(["git", "push", "origin", "main"])

print("=== [2/4] Triggering Blender Cloud Render on GitHub Actions ===")
out, err, code = run_cmd([
    "gh", "workflow", "run", WORKFLOW,
    "-R", REPO,
    "-f", "script_name=scenes/wojtek_3d.py",
    "-f", "output_name=wojtek_blender_cloud.mp4"
])
print(f"Trigger status: {out or err or 'OK'}")

# Wait 5 seconds for GitHub to register the new run
time.sleep(6)

out, err, code = run_cmd([
    "gh", "run", "list",
    "-R", REPO,
    "--workflow=" + WORKFLOW,
    "--json", "databaseId,status,conclusion,url",
    "-L", "1"
])

runs = json.loads(out)
if not runs:
    print("[ERROR] No workflow runs found!")
    sys.exit(1)

run_id = str(runs[0]["databaseId"])
run_url = runs[0].get("url", "")
print(f"Active GitHub Actions Run ID: {run_id}")
print(f"Run URL: {run_url}")

print("=== [3/4] Waiting for Blender 3D Cloud Render to Complete ===")
# Watch run until done
watch_cmd = ["gh", "run", "watch", run_id, "-R", REPO, "--interval", "10"]
subprocess.run(watch_cmd, cwd=BASE_DIR)

print("=== [4/4] Downloading Rendered 3D Video Artifact ===")
dl_out, dl_err, dl_code = run_cmd([
    "gh", "run", "download", run_id,
    "-R", REPO,
    "-D", OUT_DIR
])
print(f"Download output: {dl_out or 'Downloaded successfully'}")

# Locate downloaded mp4
target_mp4 = None
for root_d, _, files in os.walk(OUT_DIR):
    for f in files:
        if f.endswith(".mp4"):
            target_mp4 = os.path.join(root_d, f)
            break

if target_mp4 and os.path.exists(target_mp4):
    final_dest = "/sdcard/DCIM/Camera/Blender_Cloud_Wojtek_3D.mp4"
    brain_dest = "/data/user/0/ai.antigem/files/home/.gemini/antigravity-cli/brain/48a65338-7455-4cfd-9838-109527e8b8fe/blender_cloud_wojtek_3d.mp4"
    subprocess.run(["cp", target_mp4, final_dest], check=True)
    subprocess.run(["cp", target_mp4, brain_dest], check=True)
    subprocess.run(["am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE", "-d", f"file://{final_dest}", "--user", "0"], stderr=subprocess.DEVNULL)
    print(f"\n[SUCCESS] 3D Blender Video is READY and in phone gallery:")
    print(f"Gallery Path: {final_dest}")
    print(f"Brain Path:   {brain_dest}")
else:
    print(f"[WARN] MP4 not found in {OUT_DIR}. Check GitHub Actions log: {run_url}")

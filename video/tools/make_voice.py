"""Generate one English narration MP3 per scene with edge-tts, then write durations."""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
NARRATION = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "narration.json"
OUT = HERE.parent / "public" / (sys.argv[2] if len(sys.argv) > 2 else "voice")
TABLE = HERE.parent / "src" / (sys.argv[3] if len(sys.argv) > 3 else "voice.json")
VOICE = sys.argv[4] if len(sys.argv) > 4 else "en-US-AndrewNeural"
RETRIES = 12


def speak(scene: dict) -> Path:
    target = OUT / f"{scene['id']}.mp3"
    if target.exists() and target.stat().st_size > 1000:
        return target  # resume: keep clips already generated
    cmd = [sys.executable, "-m", "edge_tts", "--voice", VOICE,
           "--text", scene["text"], "--write-media", str(target)]
    for attempt in range(RETRIES):
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=180)
            ok = result.returncode == 0
        except subprocess.TimeoutExpired:  # edge-tts sometimes hangs after writing the audio
            ok = True
        if ok and target.exists() and target.stat().st_size > 1000:
            return target
        print(f"  retry {attempt + 1} for {scene['id']}", file=sys.stderr)
        time.sleep(8 + 6 * attempt)  # the service is flaky; back off
    raise RuntimeError(f"edge-tts failed for {scene['id']}")


def duration(path: Path) -> float:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
           "-of", "default=nw=1:nk=1", str(path)]
    return float(subprocess.check_output(cmd).decode().strip())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    scenes = json.loads(NARRATION.read_text(encoding="utf-8"))
    files = [speak(s) for s in scenes]
    table = [{"id": s["id"], "seconds": round(duration(f), 3)} for s, f in zip(scenes, files)]
    TABLE.write_text(json.dumps(table, indent=1), encoding="utf-8")
    for row in table:
        print(f"{row['id']:14s} {row['seconds']:6.1f}s")
    print("total", round(sum(r["seconds"] for r in table), 1), "s")


main()

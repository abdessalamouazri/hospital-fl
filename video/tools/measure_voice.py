"""Write src/voice.json from the clip durations (ffprobe) and print the speaking rate
per scene, so a truncated clip stands out. Use when make_voice.py cannot find ffprobe."""
import json
import sys
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
FFPROBE = shutil.which("ffprobe") or r"C:\Users\wizli\AppData\Local\Microsoft\WinGet\Links\ffprobe.exe"


def duration(path: Path) -> float:
    cmd = [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)]
    return float(subprocess.check_output(cmd).decode().strip())


def main() -> None:
    narration = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "narration.json"
    voice_dir = sys.argv[2] if len(sys.argv) > 2 else "voice"
    table_name = sys.argv[3] if len(sys.argv) > 3 else "voice.json"
    scenes = json.loads(narration.read_text(encoding="utf-8"))
    table = [{"id": s["id"], "seconds": round(duration(HERE.parent / "public" / voice_dir / f"{s['id']}.mp3"), 3)} for s in scenes]
    (HERE.parent / "src" / table_name).write_text(json.dumps(table, indent=1), encoding="utf-8")
    for s, row in zip(scenes, table):
        print(f"{row['id']:14s} {row['seconds']:6.1f}s  {len(s['text']) / row['seconds']:5.1f} chars/s")
    total = sum(r["seconds"] for r in table)
    print(f"total {total:.1f} s = {total / 60:.1f} min")


if __name__ == "__main__":
    main()

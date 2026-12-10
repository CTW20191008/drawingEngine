import subprocess
import tempfile
from pathlib import Path

from .colors import VOICE
from .paths import miniprogram_out, tmp_audio


def synthesize(word, url):
    """
    Speak a word with macOS `say`, then convert to AAC .m4a.
    Direct `say -o *.m4a` can emit an unusable container on some hosts,
    so we go say → AIFF → WAV → Apple MPEG-4 Audio (m4af).
    """
    dest = miniprogram_out() / url.lstrip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    work_root = tmp_audio()
    work_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work_root) as td:
        work = Path(td)
        aiff = work / f"{dest.stem}.aiff"
        wav = work / f"{dest.stem}.wav"
        for voice in (VOICE, "Daniel"):
            result = subprocess.run(["say", "-v", voice, "-r", "150", "-o", str(aiff), word])
            if result.returncode == 0 and aiff.exists() and aiff.stat().st_size > 1000:
                break
        else:
            raise RuntimeError(f"unable to synthesize {word}")
        if dest.exists():
            dest.unlink()
        subprocess.check_call(["afconvert", "-f", "WAVE", "-d", "LEI16", str(aiff), str(wav)])
        # Apple m4af (not mp4f) matches the rest of the catalog clips.
        subprocess.check_call(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", str(wav), str(dest)])
    if not dest.exists() or dest.stat().st_size < 1000:
        raise RuntimeError(f"m4a conversion failed for {word}")
    return dest

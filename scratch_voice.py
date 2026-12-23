"""Offline robotic read for blocking and timing. Run one take per process."""
import ctypes as c
from pathlib import Path
import sys
import wave
import espeakng_loader as engine


def speak(lang, script, target):
    if lang not in ("ka", "en-us"):
        raise ValueError("Select ka or en-us")
    text = Path(script).read_text("utf-8-sig").strip().encode("utf8")
    if not text or b"\0" in text or len(text)>8000:
        raise ValueError("Supply a single UTF-8 line or short passage")
    lib = engine.load_library()
    rate = lib.espeak_Initialize(2, 0, str(Path(engine.get_data_path()).parent).encode(), 0x8000)
    if rate <= 0 or lib.espeak_SetVoiceByName(lang.encode()):
        raise RuntimeError("Voice unavailable")
    parts = []

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
    def receive(samples, length, events):
        if samples and length>0:
            parts.append(c.string_at(samples, length*2))
        return 0

    lib.espeak_SetSynthCallback(receive)
    lib.espeak_Synth.argtypes = [c.c_char_p,c.c_size_t,c.c_uint,c.c_int,c.c_uint,c.c_uint,c.c_void_p,c.c_void_p]
    status = lib.espeak_Synth(text,len(text)+1,0,1,0,1,None,None)
    lib.espeak_Terminate()
    data = b"".join(parts)
    if status or not data or not any(data):
        raise RuntimeError("Empty synthesis")
    with open(target,"xb") as stream, wave.open(stream,"wb") as w:
        w.setparams((1,2,rate,0,"NONE","uncompressed"))
        w.writeframes(data)
    print(f"Scratch {lang}: {len(data)/2/rate:.3f} s")


if __name__=="__main__":
    speak(*sys.argv[1:])

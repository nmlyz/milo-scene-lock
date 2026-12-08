import os
import stat
import tempfile

TEXT = """MILO FORMULA: paste A+B verbatim every scene; change only [SCENE].
A: Milo, orange tabby, 2.5 heads tall, teal eyes, 3 forehead stripes, white left forepaw, nicked right ear, no collar, gouache texture.
B: brass rain lantern, ribbed glass, amber core, held by top ring.
PROMPT=A+B+[SCENE]+35mm slow dolly/pan, blue-grey rain vs amber key, #2E4057/#7FA6B8/#F2A541, 16:9. NEG: extra cats, collar, daylight, 3D, text.
WORKFLOW: 1 Keyframe/scene (Midjourney --ar 16:9 --sref Milo-sheet --sw 250). 2 Image-to-video (Kling 5s 24fps motion 3/10), each clip from prior last frame. 3 Regenerate if stripes/paw/ear/eyes drift. 4 Upscale, one LUT, grain 12%.
SOUND same stems throughout: rain -18dB thinning as glow rises; lantern hum 220Hz -24dB never stops; piano E-G-A-G 72bpm from scene 3; one meow set, no dialogue.
SCENES: 1 Rainy street, shake-off, lantern dark. 2 Awning drips, ears lift. 3 Puddles catch amber, motif in. 4 Nudge, glow blooms, rain eases. 5 Dawn, lantern lit, trot home, hum remains."""


def main():
    if not 1 <= len(TEXT) <= 1000 or not TEXT.strip():
        raise SystemExit("text outside gate")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = (TEXT + "\n").encode("utf-8")
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        dest = os.path.join(out_dir, "entry.txt")
        os.replace(tmp, dest)
        with open(dest, "rb") as f:
            if f.read() != data:
                raise SystemExit("read-back mismatch")
        if stat.S_IMODE(os.stat(dest).st_mode) != 0o644:
            raise SystemExit("mode mismatch")
        dfd = os.open(out_dir, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


if __name__ == "__main__":
    main()

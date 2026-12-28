"""Run each monitor test in its own VICE process and disposable capture directory."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile


def firmware():
    if not os.getenv("C64_ROMS"):
        return []
    directory = Path(os.environ["C64_ROMS"])
    args = []
    for name in ("kernal", "basic", "chargen"):
        files = [p for p in directory.glob(name + "*") if p.is_file()]
        if len(files) != 1:
            sys.exit(f"Expected one {name} ROM in {directory}, found {len(files)}")
        args.extend(["-" + name, str(files[0])])
    return args


def run(standard, label, **checks):
    print(f"{standard.upper()} {label}", flush=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    command = ["x64sc", "-" + standard, *firmware(), "-drive8type", "0",
               "+sound", "-warp", "-cartcrt", "barnacle.crt", "-remotemonitor",
               "-remotemonitoraddress", "ip4://127.0.0.1:" + port]
    with tempfile.TemporaryDirectory() as shots, tempfile.TemporaryFile() as log:
        # A shell used for manual captures may still have CHECK_BEACH set,
        # which would silently end the full playthrough after the first room.
        env = os.environ.copy()
        for flag in ("CHECK_BEACH", "CHECK_SPLIT", "CHECK_HELD", "ACTIONS",
                     "NUMBER_KEYS", "SKIP_OFFER", "PREVIEW", "PYTHONOPTIMIZE"):
            env.pop(flag, None)
        env.update(PORT=port, SHOTS=shots, **checks)
        vice = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        try:
            # Give the cartridge time to reach the title in warp mode.
            try:
                vice.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            else:
                sys.exit("VICE exited during startup. Check the display and C64 ROMs.")
            subprocess.run([sys.executable, "-m", "tests.vice"], env=env,
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
            vice.wait(timeout=10)
        except (SystemExit, subprocess.SubprocessError):
            log.seek(0)
            print(log.read().decode(errors="replace")[-3000:], file=sys.stderr)
            raise
        finally:
            if vice.poll() is None:
                vice.kill()
                vice.wait()
    print("Passed", flush=True)


if __name__ == "__main__":
    for standard in ("pal", "ntsc"):
        run(standard, "beach movement", CHECK_BEACH="1")
        keys = dict(NUMBER_KEYS="1", SKIP_OFFER="1") if standard == "pal" else {}
        run(standard, "playthrough and screen split", CHECK_SPLIT="1",
            ACTIONS="1", CHECK_HELD="1", **keys)

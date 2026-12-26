"""Command line: dronehear demo | listen FILE | mic | synth FILE | evaluate"""

from __future__ import annotations

import argparse
from importlib.resources import files

import numpy as np

from .audio import read_wav, record, write_wav
from .classifier import Net
from .scene import PLACES, flight, follow, listen, nodes
from .synth import CLASSES, FS, mix

NOTE = "Teaching demo trained on synthetic sound. It is not DDDS and it is not a detector to rely on."


def bar(p: float) -> str:
    return ("#" * round(p * 20)).ljust(20, ".")


def show(rows: list[dict]) -> None:
    for r in rows:
        print(f"{r['t']:6.1f} s  [{bar(r['p'])}] {r['p']:.2f}  {r['class']:<10}{'ALARM' if r['alarm'] else ''}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dronehear", description=NOTE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("demo", help="a synthetic drone flies past three groups of microphones")
    p.add_argument("--seed", type=int, default=3)
    p.add_argument("--kind", choices=CLASSES[:3], default="wind")
    p = sub.add_parser("listen", help="analyse a wav file")
    p.add_argument("file")
    p.add_argument("--channel", type=int, default=0)
    p = sub.add_parser("mic", help="listen to the microphone of the computer")
    p.add_argument("--seconds", type=float, default=10)
    p = sub.add_parser("synth", help="write a synthetic sound to a wav file")
    p.add_argument("file")
    p.add_argument("--kind", choices=CLASSES[:3], default="wind")
    p.add_argument("--snr", type=float, help="add a drone, in dB against the background")
    p.add_argument("--seconds", type=float, default=5)
    p.add_argument("--seed", type=int, default=0)
    p = sub.add_parser("evaluate", help="train again and write results.json")
    p.add_argument("--out", default="results.json")
    p.add_argument("--model")
    p.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "evaluate":
        from .evaluate import run

        r = run(a.out, a.model, a.quick)
        n = r["classification"]["network"]
        print(f"AUC {n['auc']}, found at 1% false alarms {n['detected_at_1pct']}, written to {a.out}")
        return 0
    if a.cmd == "synth":
        write_wav(a.file, mix(np.random.default_rng(a.seed), int(a.seconds * FS), a.kind, a.snr))
        print("written", a.file)
        return 0

    net = Net.load(files("dronehear") / "model.npz")
    print(NOTE)
    if a.cmd == "listen":
        show(listen(read_wav(a.file)[a.channel], net))
    elif a.cmd == "mic":
        show(listen(record(a.seconds), net))
    else:
        rng = np.random.default_rng(a.seed)
        print("three places with four microphones each, a flight of 24 s, positions in metres")
        for r in follow(flight(rng, nodes(PLACES), kind=a.kind), net):
            (x, y), (u, v) = r["place"], r["true"]
            miss = np.hypot(x - u, y - v)
            state = "ALARM" if r["alarm"] else ""
            print(
                f"{r['t']:5.1f} s  [{bar(r['p'].max())}]  found {x:7.1f} {y:7.1f}   true {u:7.1f} {v:7.1f}"
                f"   miss {miss:6.1f} m  {state}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

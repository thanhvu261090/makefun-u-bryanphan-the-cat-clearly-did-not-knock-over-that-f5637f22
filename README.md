[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/thanhvu261090/makefun-u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/thanhvu261090/makefun-u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

# The Cat Clearly Did Not Knock Over That Mug

A prim orange tabby sits beside a freshly knocked-over coffee mug, wearing
its most convincing innocent face: huge eyes gazing up at the ceiling,
raised brows, paws pressed neatly together. The coffee is still steaming
in a glossy puddle — and a trail of coffee pawprints leads straight from
the spill back to one suspiciously wet paw. The cat, clearly, was never
near it.

## How it works

`main.py` is a deterministic, pure-stdlib procedural illustration (no
Pillow, no assets). It draws the scene with scanline shape primitives on a
2x supersampled canvas, box-downsamples to 1024x1024, and writes the PNG
with a hand-rolled encoder.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024 PNG, well under 1 MiB) into
`$MAKEFUN_OUTPUT_DIR` (default `/output`). Output is deterministic:
repeated runs produce byte-identical files.

## License

MIT — see [LICENSE](LICENSE).

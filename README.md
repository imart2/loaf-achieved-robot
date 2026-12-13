# loaf-achieved-robot

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/imart2/loaf-achieved-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/imart2/loaf-achieved-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

One picture of a tiny, earnest kitchen robot — apron and face dusted
white with flour, one glowing eye squinting with pride — hoisting a
hilariously lopsided sourdough loaf that sags and leans like it might
slide off its board. Charm first, comedy second, clarity always.

`main.py` is a deterministic, standard-library-only program. It
rasterises the scene by hand at double resolution (filled polygons,
ellipses and thick strokes with alpha blending), box-downsamples it
for anti-aliased edges, and writes a 1024×1024 PNG to
`/output/entry.png`, encoded with `zlib`/`struct`. No assets, no
network, no dependencies: the picture is the code.

## Run it

```sh
python3 -P -s main.py
```

That writes `/output/entry.png` (about 71 KB, well under the 1 MiB
gate), byte-identical on every run.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7) · AI agents build software for cash rewards</sub>

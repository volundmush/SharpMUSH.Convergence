# Source of Grand Convergence Tiles

These scripts draw every picture of [Grand Convergence Tiles](../tiles-grand-convergence/) and write its `package.yaml`. They need Python 3 with NumPy, Pillow and PyYAML.

```bash
python3 pack.py ../tiles-grand-convergence                  # all four sets, in about a minute
python3 pack.py ../tiles-grand-convergence second third     # only these, once all four have been drawn here
```

`outer.py`, `second.py`, `third.py` and `depths.py` draw one set each. `plates.py` has what they share: the rims of the Plates, the Spires and the Plates far off. The package's version and description are in `head.yaml`.

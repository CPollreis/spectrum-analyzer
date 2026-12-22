# Spectrum Analyzer

A physical audio spectrum analyzer built from stacked acrylic rows: 32 columns by 20 rows, lit by 640 WS2812B LEDs.

![Frame render](cad/render/frame_iso.png)

## Layout

| Path | Contents |
| --- | --- |
| `SPECS.md` | Confirmed dimensions, hardware list and open questions |
| `cad/` | Frame source (`*.sculta`), build script and 3D viewer |
| `cad/cut/` | DXF files for the flat-cut base (mm, no kerf compensation) |
| `cad/print/` | STL files for the 3D printed parts |
| `cad/render/`, `cad/draft/` | Renders of the frame and early end-section drafts |
| `reference/` | Acrylic row drawing and LED strip photos |
| `hardware/` | KiCad projects for the main board and bay boards, with the design notes |

## Rebuild the CAD

Needs Python 3 and `sculta` on your PATH.

```sh
python3 -I cad/build.py
python3 -I cad/viewer.py
```

Then open `cad/viewer.html` for the 3D viewer.

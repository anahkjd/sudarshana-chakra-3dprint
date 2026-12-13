# Sudarshana Chakra for a Home Temple (3D printable)

A flat-backed Sudarshana chakra that stands on top of a home temple, modelled on the Nila Chakra of the Jagannath temple in Puri. It prints on an ordinary filament printer with no supports.

| Standard, with optional mast | Garland version |
|---|---|
| <img src="images/standard_with_mast.png" width="300"> | <img src="images/garland.png" width="300"> |

**Size at 100%:** 118 mm wide × 159.5 mm tall × 64 mm deep (219.5 mm tall with the mast).
**Printer bed needed:** 180 × 180 mm.

> **Status:** the files are checked as watertight and the proportions are verified on screen, but this design has not been test-printed yet. Please open an issue with a photo if you print one.

## What to print

You need **one wheel and one base**. The mast is optional.

| File | What it is | Print this way up |
|---|---|---|
| `stl/chakra_wheel_standard.stl` | Wheel with domed studs and hub | Flat back on the bed |
| `stl/chakra_wheel_garland.stl` | Same wheel with 2.6 mm thread holes (six in the rim, one in the hub) for tying a mala | Flat back on the bed |
| `stl/chakra_base.stl` | Pedestal with a slot for the wheel | Wide end on the bed |
| `stl/chakra_mast_addon.stl` | Optional mast with a spear tip | Lying flat |

Print either the standard wheel or the garland wheel, not both.

## Print settings

| Setting | Wheel | Base | Mast |
|---|---|---|---|
| Layer height | 0.2 mm (0.12 mm for crisper relief) | 0.2 mm | 0.2 mm |
| Nozzle | 0.4 mm | 0.4 mm | 0.4 mm |
| Walls | 3 | 3 | solid |
| Infill | 20% | 15–20% | 100% |
| Supports | none | none | none |
| Bed adhesion | 5 mm brim if the flame tips lift | none | brim |

**Material.** PLA is fine indoors and paints easily. Use PETG if the temple sits in a sunny window or a lamp burns directly below it. Resin gives sharper detail, but the flame tips become brittle.

**Orientation check.** In the slicer, the wheel should lie flat with the raised pattern facing up. The base should sit on its widest face with the slot on top.

## Assembly

1. Remove any brim. Check that the tab at the bottom of the wheel slides into the base slot until the flange sits on the base. If it is tight, sand the flat faces of the tab lightly; do not force it.
2. Paint before gluing (see Finish).
3. Fix the tab with a drop of superglue or epoxy, or leave it unglued so the wheel lifts off for cleaning.
4. **Mast (optional).** Lay the printed mast, or a 2 mm brass rod 90–100 mm long, in the groove on the back of the wheel. The groove runs from the rim up through the top loop. Glue it in place. The brass rod is much stronger than the printed mast.
5. **Garland version.** Tie thread through any pair of rim holes, or hang a short mala from the hub hole.
6. Stick a felt pad under the base so it does not mark the temple.

**Stability.** The assembly has to lean about 33° before it tips, so it needs no added weight. If you want more, fill the hollow cone under the base with coins or steel shot and seal it with glue or a felt disc.

## Finish

- **No paint:** print in a silk gold, brass or bronze filament.
- **Painted:** sand with 240 then 400 grit, spray a filler primer, then apply metallic acrylic. A thin dark wash wiped off the high points makes the bands and spoke ridges stand out. A green wash over brass gives the aged look of the Puri wheel.
- **Real metal:** home printers do not print solid metal. You can print in brass- or bronze-filled filament (use a hardened nozzle), or send these files to a print service that casts in brass or bronze. Ask the service to confirm that the 1.8 mm flame tips and 4 mm plate meet their minimums.

## Changing the size

Scale **every part by the same percentage** in the slicer so the wheel still fits the base.

| Scale | Assembled W × H × D (mm) | Bed needed (mm) | Flame tip width (mm) | Mast rod (mm) |
|---|---|---|---|---|
| 75% | 88 × 120 × 48 | 120 | 1.35 (smallest advisable) | 1.5 |
| 100% | 118 × 160 × 64 | 180 | 1.8 | 2 |
| 125% | 147 × 199 × 80 | 180 | 2.25 | 2.5 |
| 150% | 177 × 239 × 96 | 220 | 2.7 | 3 |
| 200% | 235 × 319 × 128 | 300 | 3.6 | 4 |

## Drawing

![Dimensioned front and side drawing](images/drawing.png)

The full design sheet is in `docs/design-sheet.html`. Download it and open it in a browser.

## Shastric notes

The texts do not give one fixed form for the Sudarshana chakra, so this design follows the Puri wheel. Nothing here is a ruling; please confirm the open points with someone who has shastric knowledge.

| Feature | In this model | Status |
|---|---|---|
| Spokes | Eight, as published descriptions of the Nila Chakra give | Sourced |
| Rim ornaments, count and direction | Eight, each leaning up toward the mast | Sourced |
| Rim ornaments, form | Simplified flames. The originals are described as Navagunjara figures, which would not print legibly at this size | **Confirm** |
| Proportions | Taken from a reference photograph; no published measured drawing was found | Design choice |
| Flag | Left out. At Puri the flag on the wheel, the Patita Pavana, is itself revered | **Confirm** |
| Material | Painted plastic. The original is ashtadhatu, an alloy of eight metals | **Confirm** |
| Placement | Centred on top of the home temple, face to the front | **Confirm** |

Sources: [Nila Chakra (Wikipedia)](https://en.wikipedia.org/wiki/Nila_Chakra), [Orissa Review, July 2010](https://magazines.odisha.gov.in/Orissareview/2010/July/engpdf/45-47.pdf), [Architecture of Jagannath Temple (History of Odisha)](https://www.historyofodisha.in/architecture-of-jagannath-temple-or-shree-mandira/).

## Modifying the design

The model is generated by `src/chakra.py`. Every dimension is a named value in the `P` block at the top of the file (spoke count, rim radius, flame length, tip radius, base size, fit clearance and so on).

```bash
pip install -r requirements.txt
python3 src/chakra.py --out out            # writes the four STL files to out/
python3 src/chakra.py --scale 1.5 --out out
```

## Repository layout

```
stl/      print-ready files
src/      parametric source (Python)
docs/     design sheet
images/   renders and drawing
```

# Otherworld Sans · 0.101

The reading companion to Otherworld Serif, in three weights. The rising t refers to the original name. The lowercase w uses straight diagonals and flat ends. The uppercase I has bars, the l has a hooked foot, and 1 has a diagonal entry. Medium and Semibold are generated from Regular with contour and spacing adjustments. They are first proofs and still need reading tests on devices.

For body copy try 15–17 px on a phone and 14–16 px on desktop. The single-storey option changes the unaccented lowercase a in Otherworld Sans.

## Install or embed

On Mac open the three OTF files in Font Book. Use TTF instead if your application needs it. Avoid installing both sets at once. For a web project copy otherworld-sans.css and the fonts directory, link the stylesheet, and use font-family "Otherworld Sans", Figtree, sans-serif. The web styles declare 400, 500 and 600. Figtree must be loaded separately in your project.

Use font-variant-numeric: tabular-nums for tables, slashed-zero for identifiers, and font-feature-settings: "ss01" for the alternate a. Each file has 401 glyphs, 388 encoded characters and coverage of printable ASCII, Latin-1 and Latin Extended-A. Use precomposed accented letters. This cut has no italics, manual hinting, general mark positioning or non-Latin alphabets.

## Build

Install requirements.txt in a Python virtual environment. From this directory run python build.py Regular, python build.py Medium and python build.py Semibold. Run python verify.py and python check_pairs.py fonts/*.otf fonts/*.ttf. The latter checks intersections of shaped pairs of visible characters with and without alternate forms. These checks cannot judge legibility.

For building and working on Otherworld only. See the [brand terms](../../../BRAND.md).

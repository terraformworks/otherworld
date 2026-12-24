# Otherworld Serif Regular · 0.200

An upright display face, drawn from the nine letters of the Otherworld wordmark. No third-party typeface files are required.

## Use

On Mac, open fonts/OtherworldSerif-Regular.otf in Font Book and choose Install. The TTF is an alternative with the same family name. Install only one. For the web, use the WOFF2 with otherworld.css. Use the gallery type tester to type without installing.

Use Otherworld Serif for names, headlines and short passages. Start at 40 px or larger, normal tracking and 1.1 line height. Check upper accents and descenders in multiline settings. Keep a sans serif for small interface labels.

In an OpenType application, activate stylistic set 1 on the exact text “Otherworld” for the original wordmark proportions and spacing. In CSS use the supplied wordmark class. Standard text has independent letters, pair spacing and five standard ligatures. Use the original SVG when identical vector paths are needed. Font curves are rounded to the font grid.

## Changes since 0.100

The original nine source outlines and wordmark are unchanged. The new Q has a full sweeping tail with a shorter contextual version for descending neighbours. The R has a redrawn leg. Spacing has been tuned around diagonals, capitals and punctuation. A lighter rupee sign carries the R’s flared foot.

The default ligatures are ff, fi, fl, ffi and ffl. Contextual alternates (calt) shorten f or ff before ascenders, as in “offbeat”. Discretionary ligatures (dlig) add an optional joined stroke in ft and tt. In the gallery try “Letters after midnight” with the optional joins. Leave tracking at zero when testing ligatures. Browser engines may disable them when tracking is adjusted.

## Scope

407 glyphs, 395 encoded characters. Printable ASCII, Latin-1, Latin Extended-A, additional accented letters, currencies including the rupee, arrows and punctuation. This is one weight and style. No italic, bold, variable axes, Indic scripts or general combining mark positioning. Use precomposed accented characters. Treat small sizes, language coverage and less common kerning pairs as areas for further proofing.

For building and working on Otherworld only. See the [brand terms](../../../BRAND.md).

## Rebuild

In a Python virtual environment, run `python -m pip install -r requirements.txt`, then `python build.py` and `python verify.py`. Use `python check_pairs.py fonts/*.otf fonts/*.ttf` for the shaped pair intersection test. Edit letters.py for outlines and spacing.py for pair adjustments. Otherworld.svg is the frozen source for the nine letters.

## Otherworld Serif Text

The same face with a straight lowercase w, for longer sentences. Only w, ŵ, ẁ, ẃ and ẅ differ. Use Otherworld Serif for headlines and the wordmark, and Otherworld Serif Text for sentences it speaks. It is a separate family, so both can be installed. Build and check with `python build.py Text`, `python verify.py Text` and `python check_pairs.py fonts/OtherworldSerifText-Regular.*`.

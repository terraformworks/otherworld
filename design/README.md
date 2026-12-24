# Otherworld design

The mark, typefaces, colours and painted objects behind Otherworld, with a gallery to look at them in.

| To… | Look in |
|---|---|
| Use the mark | [identity/](identity/README.md) |
| Set type | [typography/](typography/README.md) |
| Pick an object | [objects/](objects/README.md) |
| Pick a colour | [tokens/palette.json](tokens/palette.json) |
| Judge a design | [PRINCIPLES.md](PRINCIPLES.md) |

None of this is open source. The AGPL covers the code in this repository, not the name, mark, type or art. See [the brand terms](../BRAND.md).

## Open the gallery

You need Python 3.10 or later. From the top of the repository:

    python3 design/tools/build.py
    python3 design/tools/check.py
    python3 design/tools/serve.py

Then open http://127.0.0.1:64120/. It works without the internet.

## Change something

Edit the file here, build again, and look at it on white and on ink, small and large, and with motion reduced. The apps keep their own copies in `shared/`, so a change here doesn't reach them until you copy it over.

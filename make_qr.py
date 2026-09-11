#!/usr/bin/env python3
"""
Generate a QR code for your portfolio, styled in the site palette.

    python3 make_qr.py https://yourname.dev

Writes portfolio-qr.svg (for print) and portfolio-qr.png (for screens).

Notes that actually matter:
  - Point the code at YOUR domain, never a shortener. A shortener can be
    discontinued or paywalled, and you can't edit a code once it's printed.
    If the URL is yours, you can always change where it redirects.
  - Shorter URL = fewer modules = scans reliably at smaller print sizes.
    https://dana.dev needs far less area than a long path.
  - Dark-on-light only. Scanners need luminance contrast, so the bright
    cyan is not usable here even though it's the site accent.
"""

import sys
import segno

# Site palette. DARK must stay dark for scanners to read it.
DARK = "#233329"   # deepest step of the ramp
LIGHT = "#FFFFFF"  # keep near-white; #E6EFE4 also works on coated stock

# 'Q' recovers from ~25% damage. Good for print that gets handled.
# Use 'H' (~30%) only if you're placing a logo in the center.
ERROR_LEVEL = "Q"


def build(url: str, stem: str = "portfolio-qr") -> None:
    qr = segno.make(url, error=ERROR_LEVEL)

    # Vector, for anything printed.
    qr.save(
        f"{stem}.svg",
        scale=10,
        border=4,          # quiet zone; below 4 modules scanning degrades
        dark=DARK,
        light=LIGHT,
    )

    # Raster, for slides or a screen.
    qr.save(
        f"{stem}.png",
        scale=16,
        border=4,
        dark=DARK,
        light=LIGHT,
    )

    print(f"{stem}.svg and {stem}.png written")
    print(f"encoded: {url}")
    print(f"version {qr.version} · {qr.symbol_size(scale=1, border=0)[0]} modules")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 make_qr.py https://yourname.dev")
    build(sys.argv[1])

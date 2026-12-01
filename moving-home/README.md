# 🦜 Behind the Beaks: Moving Home

The flock has flown to [McRetro.net](https://mcretro.net/chirp/)! This repository contains only the farewell splash page, with a clean Git history. The accepted design was migrated from ChannelChirp/website at commit `9c13f48dfb3c14e26fafde66741703cc109f297b`; historical Git data and the final production artifact are preserved separately.

## Build and verify

Run `python3 moving-home/build.py _site` with an empty or absent `_site` directory. Serve locally with `python3 -m http.server 8000 --directory _site`.

The build publishes only the HTML, two original JXL images, seven favicon files and CNAME. It verifies the original asset blob hashes. Native JPEG XL support is required; no image fallbacks are supplied.

The photograph crossfades on hover or focus; on touch devices the images alternate every five seconds. Reduced-motion preferences are respected. Both the image and the inline McRetro.net link lead to the new home. The 60-second redirect can be cancelled when JavaScript is enabled.

## Migration safety

The migration workflow builds and runs browser tests only; it does not deploy Pages. The CNAME file records the intended final domain, not an active assignment. Deployment and custom domain cutover require separate approval. Keep the old site live until cutover is ready.

# Channel Chirp

The static farewell website for Channel Chirp, relocated from ChannelChirp/website. The original HTML, JPEG XL images and favicons are preserved byte-for-byte.

Publish from main / (root) using GitHub Pages branch deployment. The empty .nojekyll file disables Jekyll. No custom build or deploy workflow is required. The verification-only GitHub Actions workflow checks the static files and runs the original browser tests on pull requests.

Production is hosted at https://channelchirp.com/ with the custom domain configured in GitHub Pages. Keep the root CNAME file containing channelchirp.com. GitHub may write it without a trailing newline; the verification script accepts either form.

The root-relative manifest icons are intended for the production custom domain.

Visit https://mcretro.net/chirp/ for the adventures of Pudge, Tillie and Chip.

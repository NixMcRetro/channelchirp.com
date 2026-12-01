# Channel Chirp

The static farewell website for Channel Chirp, relocated from ChannelChirp/website. The original HTML, JPEG XL images and favicons are preserved byte-for-byte.

Publish from main / (root) using GitHub Pages branch deployment. The empty .nojekyll file disables Jekyll. No custom build or deploy workflow is required. The verification-only GitHub Actions workflow checks the static files and runs the original browser tests on pull requests.

During staging, CNAME is deliberately absent so branch publication cannot request channelchirp.com. Configure the custom domain only during the separately approved cutover. The original CNAME is preserved in earlier commits and the final production backup. Do not modify DNS or account verification until the cutover.

The root-relative manifest icons are intended for the final custom domain; test those again after cutover.

Visit https://mcretro.net/chirp/ for the adventures of Pudge, Tillie and Chip.

// Review the exact static page in Chrome with native JPEG XL support.
const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const destination = 'https://mcretro.net/chirp/';
const url = pathToFileURL(path.resolve('index.html')).href;

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const output = path.resolve('moving-home-preview');
  fs.mkdirSync(output, { recursive: true });
  try {
    for (const [name, width, height] of [
      ['desktop', 1440, 1000], ['mobile', 390, 844], ['narrow', 320, 800]
    ]) {
      const mobile = name !== 'desktop';
      const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1, hasTouch: mobile, isMobile: mobile });
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      page.on('requestfailed', request => errors.push(request.url()));
      await page.goto(url);
      const result = await page.evaluate(async () => {
        const imgs = [...document.querySelectorAll('.flock img')];
        await Promise.all(imgs.map(img => img.decode()));
        return {
          farewell: ['main', '.hearts', '.redirect-note'].map(selector => {
            const r = document.querySelector(selector).getBoundingClientRect();
            return { center: r.x + r.width / 2, top: r.top, bottom: r.bottom };
          }),
          width: innerWidth, height: innerHeight, documentWidth: document.documentElement.scrollWidth,
          topPadding: parseFloat(getComputedStyle(document.body).paddingTop),
          imageTextGap: document.querySelector('.farewell').getBoundingClientRect().top - document.querySelector('.flock').getBoundingClientRect().bottom,
          rootFontSize: parseFloat(getComputedStyle(document.documentElement).fontSize),
          dimensions: imgs.map(img => [img.naturalWidth, img.naturalHeight]),
          frame: (() => { const s = getComputedStyle(document.querySelector('.flock')); return [s.borderTopWidth, s.borderTopStyle, s.borderTopColor, s.paddingTop]; })(),
          rects: imgs.map(img => { const r = img.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }),
          insets: (() => { const f = document.querySelector('.flock').getBoundingClientRect(), r = imgs[0].getBoundingClientRect(); return [r.top - f.top, f.right - r.right, f.bottom - r.bottom, r.left - f.left]; })(),
          links: [...document.querySelectorAll('a')].map(a => a.href),
          headings: [...document.querySelectorAll('h1')].map(h => h.textContent.trim()),
          paragraphs: [...document.querySelectorAll('main p')].map(p => p.textContent.trim()),
          button: document.querySelector('.home-link').textContent.trim(),
          colours: ['.farewell', '.home-link', '.hearts', '.redirect-note', '#status', '#cancel'].map(selector => getComputedStyle(document.querySelector(selector)).color),
          heartsGap: document.querySelector('.hearts').getBoundingClientRect().top - document.querySelector('.farewell').getBoundingClientRect().bottom,
          touchAnimation: getComputedStyle(imgs[1]).animationName,
          animationDuration: getComputedStyle(imgs[1]).animationDuration,
          countdown: document.querySelector('#status').textContent,
          progressVisible: !document.querySelector('#progress').hidden,
          cancelVisible: !document.querySelector('#cancel').hidden,
          opacity: getComputedStyle(imgs[1]).opacity,
          duration: getComputedStyle(imgs[1]).transitionDuration
        };
      });
      assert.equal(result.width, width);
      const [main, hearts, redirect] = result.farewell;
      assert.ok(Math.abs(main.center - hearts.center) < 1, name + ': hearts off centre');
      assert.ok(Math.abs(result.imageTextGap - .75 * result.rootFontSize) < 1, name + ': unexpected image-to-text gap');
      // Roomy desktops centre the card; mobile keeps its original top alignment.
      if (mobile) {
        assert.ok(Math.abs(main.top - result.topPadding) < 1, name + ': layout not top aligned');
      } else {
        assert.ok(Math.abs(main.top - (result.height - main.bottom)) < 1, name + ': layout not vertically centred');
        assert.ok(main.top >= result.topPadding - 1, name + ': top padding lost');
      }
      assert.ok(Math.abs(main.center - redirect.center) < 1, name + ': redirect off centre');
      assert.ok(hearts.bottom <= redirect.top, name + ': redirect must follow hearts');
      assert.ok(result.documentWidth <= width, name + ': horizontal overflow');
      assert.deepEqual(result.dimensions, [[1124,1399],[1124,1399]]);
      assert.deepEqual(result.frame, ['1px', 'solid', 'rgb(0, 0, 0)', '1px']);
      assert.deepEqual(result.rects[0], result.rects[1]);
      assert.ok(result.insets.every(inset => Math.abs(inset - 2) < 0.1), name + ': uneven image frame ' + result.insets.join(', '));
      assert.deepEqual(result.links, [destination, destination]);
      assert.deepEqual(result.headings, []);
      assert.ok(result.paragraphs[0].includes('Channel Chirp has moved to McRetro.net.') && result.paragraphs[0].endsWith('The adventures of Pudge, Tillie and Chip live on!'));
      assert.equal(result.button, 'McRetro.net');
      assert.deepEqual(result.colours, Array(6).fill('rgb(0, 0, 0)'));
      assert.ok(Math.abs(result.heartsGap) < 1, name + ': unexpected gap before hearts');
      assert.match(result.countdown, /Automatically redirecting in \d+ seconds…/);
      assert.ok(result.progressVisible && result.cancelVisible);
      assert.equal(result.opacity, '0');
      assert.equal(result.duration, mobile ? '0s' : '0.6s');
      assert.equal(result.touchAnimation, mobile ? 'flock-crossfade' : 'none');
      if (mobile) assert.equal(result.animationDuration, '10s');
      assert.deepEqual(errors, []);
      await page.screenshot({ path: path.join(output, name + '.png'), fullPage: true, animations: 'allow' });
      if (!mobile) {
        await page.locator('.flock').hover();
        await page.waitForFunction(() => Number(getComputedStyle(document.querySelector('.photo')).opacity) > .99);
        await page.screenshot({ path: path.join(output, 'desktop-hover.png'), fullPage: true });
        await page.mouse.move(0, 0);
        await page.waitForFunction(() => Number(getComputedStyle(document.querySelector('.photo')).opacity) < .01);
        await page.keyboard.press('Tab');
        assert.equal(await page.locator('.flock').evaluate(a => a === document.activeElement && getComputedStyle(a).outlineStyle !== 'none'), true);
        await page.waitForFunction(() => Number(getComputedStyle(document.querySelector('.photo')).opacity) > .99);
        await page.keyboard.press('Tab');
        assert.equal(await page.locator('.home-link').evaluate(a => a === document.activeElement && getComputedStyle(a).outlineStyle !== 'none'), true);
        await page.emulateMedia({ reducedMotion: 'reduce' });
        assert.equal(await page.locator('.photo').evaluate(a => getComputedStyle(a).transitionDuration), '0s');
      }
      if (mobile) {
        // Observe the rendered animation before taking any screenshots.
        await page.bringToFront();
        console.log(name + ': animation diagnostics', await page.locator('.photo').evaluate(img => ({ name: getComputedStyle(img).animationName, state: getComputedStyle(img).animationPlayState, duration: getComputedStyle(img).animationDuration, visibility: document.visibilityState, animations: img.getAnimations().length })));
        await page.waitForFunction(() => {
          const value = Number(getComputedStyle(document.querySelector('.photo')).opacity);
          return value > .1 && value < .9;
        }, null, { timeout: 11000 });
        await page.waitForFunction(() => Number(getComputedStyle(document.querySelector('.photo')).opacity) > .99, null, { timeout: 2000 });
        await page.screenshot({ path: path.join(output, name + '-photo.png'), fullPage: true, animations: 'allow' });
        await page.waitForFunction(() => Number(getComputedStyle(document.querySelector('.photo')).opacity) < .01, null, { timeout: 11000 });
        await page.emulateMedia({ reducedMotion: 'reduce' });
        assert.equal(await page.locator('.photo').evaluate(img => getComputedStyle(img).animationName), 'none');
        assert.equal(await page.locator('.photo').evaluate(img => getComputedStyle(img).opacity), '0');
      }
      await page.close();
      const noJS = await browser.newPage({ viewport: { width, height }, javaScriptEnabled: false });
      await noJS.goto(url);
      assert.equal(await noJS.locator('.flock').getAttribute('href'), destination);
      assert.equal(await noJS.locator('.home-link').getAttribute('href'), destination);
      assert.ok(await noJS.locator('.flock img').first().isVisible());
      assert.equal(await noJS.locator('meta[http-equiv="refresh"]').getAttribute('content'), '60; url=' + destination);
      assert.equal(await noJS.locator('#cancel').isVisible(), false);
      await noJS.close();
      console.log(name + ': JXL decoding, layout, crossfade, links and redirect markup passed');
    }
    // Verify resized desktop windows, independently of touch/mobile emulation.
    const compact = await browser.newPage({ viewport: { width: 1200, height: 700 } });
    await compact.goto(url);
    for (const viewport of [{ width: 1200, height: 700 }, { width: 700, height: 1000 }]) {
      await compact.setViewportSize(viewport);
      assert.ok(await compact.locator('main').evaluate(el => Math.abs(el.getBoundingClientRect().top - parseFloat(getComputedStyle(document.body).paddingTop)) < 1));
    }
    await compact.close();
    // Accelerate time without waiting a full minute or contacting the live destination.
    const timerPage = await browser.newPage();
    await timerPage.clock.install();
    await timerPage.route(destination, route => route.fulfill({ body: 'redirect target' }));
    await timerPage.goto(url);
    await timerPage.clock.fastForward(30000);
    assert.match(await timerPage.locator('#status').textContent(), /in (29|30) seconds/);
    const width = await timerPage.locator('#bar').evaluate(el => parseFloat(el.style.width));
    assert.ok(width > 45 && width < 55);
    await timerPage.locator('#cancel').click();
    await timerPage.clock.fastForward(60000);
    assert.equal(timerPage.url(), url);
    assert.equal(await timerPage.locator('#status').textContent(), 'Automatic redirect cancelled.');
    assert.equal(await timerPage.locator('#progress').isVisible(), false);
    await timerPage.reload();
    await timerPage.clock.fastForward(60000);
    await timerPage.waitForURL(destination);
    await timerPage.close();
    console.log('Countdown, shrinking bar, cancellation and automatic redirect passed');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });

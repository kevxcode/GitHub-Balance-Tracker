import { chromium } from "playwright-core";
import fs from "node:fs";
import path from "node:path";

const [outDir, ...users] = process.argv.slice(2);
if (!outDir || users.length === 0) {
  console.error("Usage: node scripts/capture_cards.mjs <output-dir> <username> [username...]");
  process.exit(2);
}
fs.mkdirSync(outDir, { recursive: true });

const BASE_URL = process.env.GITWORTH_BASE_URL || "https://my.gitworth.workers.dev";
const EXECUTABLE_PATH = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined;
const MAX_WAIT_MS = 45 * 60 * 1000;
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function parseProfile(html) {
  const unpacked = html.replace(/\\"/g, '"');
  const start = unpacked.indexOf('"profile":{');
  if (start === -1) return null;
  const chunk = unpacked.slice(start, start + 2500);
  const pick = (re) => {
    const m = chunk.match(re);
    return m ? m[1] : null;
  };
  const num = (re) => {
    const v = pick(re);
    return v === null ? null : Number(v);
  };
  const total = num(/"total":([0-9.]+)/);
  const percent = pick(/"percent":"([^"]+)"/);
  if (total === null || percent === null) return null;
  return {
    username: pick(/"username":"([^"]+)"/),
    checkedAt: num(/"checkedAt":(\d+)/),
    total,
    title: pick(/"title":"([^"]*)"/),
    percent,
    sample: pick(/"sample":(true|false)/) === "true",
    referenceSample: pick(/"referenceSample":(true|false)/) === "true",
  };
}

function pngSize(file) {
  const buf = fs.readFileSync(file);
  if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") return null;
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

const browser = await chromium.launch({
  headless: true,
  executablePath: EXECUTABLE_PATH,
});
const context = await browser.newContext({
  acceptDownloads: true,
  viewport: { width: 1280, height: 900 },
});
const page = await context.newPage();
page.on("console", (msg) => {
  if (msg.type() === "error") console.warn(`[browser] ${msg.text()}`);
});

const results = {};
try {
  for (const user of users) {
    const url = `${BASE_URL}/u/${encodeURIComponent(user)}`;
    let saved = null;
    let waited = 0;
    let lastProfile = null;

    for (let attempt = 1; attempt <= 4 && !saved; attempt++) {
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 90000 });
      const button = page.getByRole("button", { name: /download card/i });
      await button.waitFor({ state: "visible", timeout: 60000 });

      const profile = parseProfile(await page.content());
      if (!profile) throw new Error(`Could not read the GitWorth profile for ${user}`);
      lastProfile = profile;

      const now = Date.now();
      const age = now - profile.checkedAt;
      const wait = profile.checkedAt + 24 * 3600 * 1000 + 2000 - now;
      if (attempt < 4 && age > 20 * 3600 * 1000 && wait > 0) {
        if (waited + wait <= MAX_WAIT_MS) {
          console.log(
            `[${user}] profile is ${(age / 3600000).toFixed(2)}h old (24h cache); waiting ${Math.ceil(wait / 1000)}s for a fresh lookup`,
          );
          await sleep(wait);
          waited += wait;
          continue;
        }
        console.warn(
          `[${user}] cached profile is ${(age / 3600000).toFixed(2)}h old and cache expiry is more than 45 min away; using it`,
        );
      }

      await page.waitForLoadState("networkidle", { timeout: 15000 }).catch(() => {});
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(1000);

      for (let downloadAttempt = 1; downloadAttempt <= 3 && !saved; downloadAttempt++) {
        try {
          const [download] = await Promise.all([
            page.waitForEvent("download", { timeout: 30000 }),
            button.click(),
          ]);
          const target = path.join(outDir, `${user}-gitworth.png`);
          await download.saveAs(target);
          const size = pngSize(target);
          if (!size || size.width !== 1200 || size.height !== 630) {
            throw new Error(`Unexpected card image dimensions: ${JSON.stringify(size)}`);
          }
          const titleTotalMatch = (await page.title()).match(/\$([\d,]+)/);
          const titleTotal = titleTotalMatch
            ? Number(titleTotalMatch[1].replace(/,/g, ""))
            : Math.round(profile.total);
          const totalDisplay = titleTotal;
          saved = {
            user,
            file: target,
            checkedAt: profile.checkedAt,
            rawTotal: profile.total,
            total: totalDisplay,
            title: profile.title,
            percent: profile.percent,
            sample: profile.sample,
            referenceSample: profile.referenceSample,
            bytes: fs.statSync(target).size,
            width: size.width,
            height: size.height,
          };
        } catch (err) {
          console.warn(
            `[${user}] download attempt ${downloadAttempt} failed: ${String(err).split("\n")[0]}`,
          );
          await page.waitForTimeout(1500);
        }
      }
    }

    if (!saved) {
      throw new Error(
        `Failed to download the GitWorth card for ${user} (last profile: ${JSON.stringify(lastProfile)})`,
      );
    }
    results[user] = saved;
    console.log(
      `[${user}] $${saved.total.toLocaleString("en-US")} | ${saved.percent} of torvalds | ${saved.title} | ` +
        `${saved.width}x${saved.height}, ${saved.bytes} bytes` +
        (saved.sample || saved.referenceSample ? " (snapshot/benchmark flag set)" : ""),
    );
  }
} finally {
  await browser.close();
}

fs.writeFileSync(path.join(outDir, "captured.json"), JSON.stringify(results, null, 2) + "\n");
console.log(`wrote ${path.join(outDir, "captured.json")}`);

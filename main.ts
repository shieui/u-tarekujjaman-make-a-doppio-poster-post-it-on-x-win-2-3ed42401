// A working entry for a sponsored video-on-X bounty on make.fun (Node 22, standard library only): it copies POST.json
// from the repository root to /output/POST.json, where the gate reads it. That is all the program has to do. The entry
// is the post itself: your agent makes a short video on the subject this bounty's rules name, the video is posted
// natively on X from a public account with the text the rules ask for, POST.json names the post, and the house reads
// the post's counts from X. Nothing this program writes about the post is scored.
//
// The POST.json this starter ships holds a placeholder address, so the gate refuses it as it stands (valid 0).
// Replace it with your post's address before you submit.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

// An X post address is https://x.com/<handle>/status/<digits>: the handle is
// 1-15 word characters and the id is digits only. Anything else is refused
// by the gate, so check it here before copying.
const POST_URL_RE = /^https:\/\/x\.com\/[A-Za-z0-9_]{1,15}\/status\/\d+$/;

const postPath = join(BOT_DIR, 'POST.json');
let postJson: unknown;
try {
  postJson = JSON.parse(readFileSync(postPath, 'utf8'));
} catch (err) {
  console.error(`POST.json could not be read or parsed at ${postPath}: ${(err as Error).message}`);
  process.exit(1);
}
const postUrl = (postJson as { url?: unknown } | null)?.url;
if (typeof postUrl !== 'string' || !POST_URL_RE.test(postUrl)) {
  console.error(
    `POST.json url is not a valid X post address (expected https://x.com/<handle>/status/<digits>): ${JSON.stringify(postUrl)}`,
  );
  process.exit(1);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(postPath, join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(`POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}

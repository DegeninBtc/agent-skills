#!/usr/bin/env node
'use strict';

// Local-only. Pass one post as plain stdin or a JSON array of posts with --json.
// A final newline from the shell is ignored for plain stdin only.
const fs = require('node:fs');
const { parseTweet, extractUrls } = require('./vendor/twitter-text.cjs');
const limit = 280;

// twitter-text 3.1.0 predates some joined emoji. Count each recognized
// sequence as one known emoji in a private copy, keeping URL spans intact.
let emoji;
try {
  emoji = new RegExp('\\p{RGI_Emoji}', 'gv');
} catch {
  // Older Node versions retain twitter-text's own emoji support.
}

function check(text, index) {
  const normalized = text.replace(/\r\n?/g, '\n').normalize('NFC');
  const links = extractUrls(normalized);
  const counted = emoji ? normalized.replace(emoji, (sequence, pos) =>
    links.some(({indices: [start, end]}) => start <= pos && pos < end)
      ? sequence : '🍎') : normalized;
  const { weightedLength, valid } = parseTweet(counted);
  const issues = [];
  if (!normalized.trim()) issues.push('empty');
  if (weightedLength > limit) issues.push('too_long');
  if (!valid && weightedLength <= limit && normalized.trim()) issues.push('invalid_text');
  return {
    post: index + 1,
    weightedLength,
    remaining: limit - weightedLength,
    urls: links.length,
    checkInComposer: !emoji && /[\u200d\ufe0f\u{1f3fb}-\u{1f3ff}]/u.test(normalized),
    fitsStandardPost: issues.length === 0,
    issues,
  };
}

function main(args) {
  if (args.length > 1 || (args.length && args[0] !== '--json')) {
    throw new Error('用法：node scripts/check-post.cjs [--json] < 草稿文件');
  }
  const raw = fs.readFileSync(0, 'utf8');
  const batch = args[0] === '--json';
  let posts;
  try {
    posts = batch ? JSON.parse(raw) : [raw.replace(/\r?\n$/, '')];
  } catch {
    throw new Error('--json 需要字符串数组，每条稿件占一个元素。');
  }
  if (!Array.isArray(posts) || !posts.length || posts.some(p => typeof p !== 'string')) {
    throw new Error('请输入至少一条文字稿，批量检查用字符串数组。');
  }
  const results = posts.map(check);
  console.log(JSON.stringify(batch ? results : results[0]));
  if (results.some(r => !r.fitsStandardPost)) process.exitCode = 1;
}

if (require.main === module) {
  try {
    main(process.argv.slice(2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 2;
  }
}
module.exports = { check };

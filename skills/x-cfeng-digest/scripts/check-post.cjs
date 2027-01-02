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

// Editorial reminders only. They never change fitsStandardPost or the exit code.
const HYPE = ['拉满', '离谱', '炸裂', '封神', '卧槽', '牛逼', '吊打', '碾压', '按在地上',
  '受得了吗', '细思极恐', '睡不着觉', '天花板', '断档'];
const CLAIMS = /零(?:外部)?(?:素材|资产|贴图|模型)|没有外部素材|全(?:部|都)?开源|完全开源|商用合规|可商用|像素级|1\s*[:：]\s*1|实时|一句(?:话|提示词)|一次(?:直出|生成)|全网|第一(?![次视人眼版集个步条位])|4K/gi;

function hintsFor(text, links) {
  const body = links.reduce((rest, { url }) => rest.replace(url, ''), text).trim();
  const hints = [];
  if (/评论区|首评|下面评论/.test(body)) hints.push('提到评论区：先备好对应的首评，没有就删掉这句');
  const claims = [...new Set(body.match(CLAIMS) || [])];
  if (claims.length) hints.push(`逐个回源帖核对：${claims.join('、')}`);
  const hype = HYPE.filter((word) => body.includes(word));
  if (hype.length > 1) hints.push(`热词偏多，留一个：${hype.join('、')}`);
  if (/[?？][!！?？]*$/.test(body)) hints.push('结尾是问句：确认读者看完视频真能回答');
  return hints;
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
    hints: hintsFor(normalized, links),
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

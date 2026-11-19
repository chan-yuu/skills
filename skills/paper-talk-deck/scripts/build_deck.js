#!/usr/bin/env node
// 用法：node build_deck.js <spec.js> <输出.pptx>
// 需要 pptxgenjs（NODE_PATH 指向安装了 pptxgenjs 的 node_modules）
const path = require('path');
const { buildDeck } = require('./deck_lib');
const [specPath, out] = process.argv.slice(2);
if (!specPath || !out) { console.error('用法: node build_deck.js <spec.js> <out.pptx>'); process.exit(1); }
const spec = require(path.resolve(specPath));
spec.__dir = path.dirname(path.resolve(specPath));
buildDeck(spec, path.resolve(out)).then(warnings => {
  console.log('wrote', out);
  if (warnings.length) {
    console.log(`\n${warnings.length} 条提示：`); warnings.forEach(w => console.log('  - ' + w));
    if (warnings.some(w => !w.startsWith('CHECK'))) { console.log('存在必须处理的问题（OVERFLOW / NOTES / TOC）'); process.exitCode = 2; }
  }
  else console.log('无警告');
});

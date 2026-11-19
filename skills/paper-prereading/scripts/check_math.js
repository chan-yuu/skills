// 用 KaTeX 逐个解析 Markdown 中的公式（跳过代码块）。由 check_math.sh 调用。
// 用法: node check_math.js <katex 安装目录> <读前文档.md>
const katex = require(require('path').join(process.argv[2], 'node_modules', 'katex'));
let md = require('fs').readFileSync(process.argv[3], 'utf8');
md = md.replace(/```[\s\S]*?```/g, '');
let n = 0;
const bad = [];
const check = (tex, display) => {
  n++;
  try {
    katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: false });
  } catch (e) {
    bad.push(tex.trim().slice(0, 80) + '  ::  ' + e.message);
  }
  return '';
};
md = md.replace(/\$\$([\s\S]+?)\$\$/g, (_, t) => check(t, true));
md.replace(/\$([^$\n]+?)\$/g, (_, t) => check(t, false));
console.log(`${n} 个公式, ${bad.length} 个错误`);
bad.forEach(b => console.log('错误:', b));
process.exit(bad.length ? 1 : 0);

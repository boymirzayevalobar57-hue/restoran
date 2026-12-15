const fs = require("fs");
const path = require("path");
const sizeOf = (f) => { // PNG o'lchamini o'qish
  const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
};
const D = require("docx");
const { Paragraph, TextRun, ImageRun, AlignmentType, HeadingLevel, Table, TableRow, TableCell, WidthType, BorderStyle, PageBreak } = D;
const ROOT = "/home/claude/restoran/";
const FONT = "Times New Roman";
const BODY = 28; // 14 pt

const figOrder = [], tabOrder = [];
const figNo = {}, tabNo = {};
function declare(figs, tabs) { figs.forEach((k, i) => figNo[k] = i + 1); tabs.forEach((k, i) => tabNo[k] = i + 1); }
let figCounter = 0, tabCounter = 0;

function fixQuotes(s) {
  return s.replace(/([oOgG])'/g, "$1‘").replace(/'/g, "’");
}
// **qalin**, *kursiv*, `kod`, {fig:key}, {tab:key}
function runs(text, opts = {}) {
  text = text.replace(/\{fig:(\w+)\}/g, (_, k) => { if (!figNo[k]) throw new Error("fig? " + k); return figNo[k] + "-rasm"; })
             .replace(/\{tab:(\w+)\}/g, (_, k) => { if (!tabNo[k]) throw new Error("tab? " + k); return tabNo[k] + "-jadval"; });
  const out = [];
  const re = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let last = 0, m;
  const push = (t, extra = {}) => { if (t) out.push(new TextRun({ text: fixQuotes(t), font: FONT, size: opts.size || BODY, ...opts.run, ...extra })); };
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index));
    const tok = m[0];
    if (tok.startsWith("`")) out.push(new TextRun({ text: tok.slice(1, -1), font: "Courier New", size: (opts.size || BODY) - 4 }));
    else if (tok.startsWith("**")) push(tok.slice(2, -2), { bold: true });
    else push(tok.slice(1, -1), { italics: true });
    last = m.index + tok.length;
  }
  push(text.slice(last));
  return out;
}
const P = (t) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED, indent: { firstLine: 709 }, spacing: { line: 360, after: 0 } });
const H = (level, t) => new Paragraph({
  heading: [null, HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][level],
  children: [new TextRun({ text: fixQuotes(t), font: FONT, size: BODY, bold: true })],
  alignment: level === 1 ? AlignmentType.CENTER : AlignmentType.JUSTIFIED,
  indent: level === 1 ? {} : { firstLine: 709 },
  keepNext: true, spacing: { line: 360, before: level === 1 ? 240 : 120, after: 120 },
  pageBreakBefore: false,
});
const H1 = (t, brk = true) => { const p = H(1, t); if (brk) p.root[1] && 0; return new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: brk, keepNext: true, alignment: AlignmentType.CENTER, spacing: { line: 360, before: 0, after: 200 }, children: [new TextRun({ text: fixQuotes(t), font: FONT, size: BODY, bold: true })] }); };
const H2 = (t) => H(2, t);
const H3 = (t) => H(3, t);

function FIG(key, file, caption, width = 560, maxH = 520) {
  figCounter++;
  if (figNo[key] !== figCounter) throw new Error(`Rasm tartibi buzildi: ${key} ${figNo[key]} != ${figCounter}`);
  const f = file.startsWith("/") ? file : ROOT + "docs/img/" + file;
  const { w, h } = sizeOf(f);
  let W = width, Hh = Math.round(W * h / w);
  if (Hh > maxH) { Hh = maxH; W = Math.round(Hh * w / h); }
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: "png", data: fs.readFileSync(f), transformation: { width: W, height: Hh }, altText: { title: caption, description: caption, name: key } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: runs(`${figCounter}-rasm. ${caption}`) }),
  ];
}
// Foydalanuvchi o'zi to'ldiradigan rasm o'rni
function PH(key, caption, hint) {
  figCounter++;
  if (figNo[key] !== figCounter) throw new Error(`Rasm tartibi buzildi: ${key}`);
  const b = { style: BorderStyle.DASHED, size: 6, color: "999999" };
  return [
    new Table({ width: { size: 9354, type: WidthType.DXA }, columnWidths: [9354],
      rows: [new TableRow({ height: { value: 2400, rule: "atLeast" }, children: [new TableCell({ width: { size: 9354, type: WidthType.DXA },
        borders: { top: b, bottom: b, left: b, right: b }, verticalAlign: "center",
        children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: fixQuotes(`[Bu yerga skrinshot qo'ying: ${hint}]`), font: FONT, size: BODY, highlight: "yellow" })] })] })] })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 }, children: runs(`${figCounter}-rasm. ${caption}`) }),
  ];
}

function CODE(text) {
  const lines = text.replace(/\n+$/, "").split("\n");
  const out = lines.map((ln, i) => new Paragraph({
    keepLines: true, keepNext: i < lines.length - 1 && i < 3, spacing: { line: 240, after: 0 }, indent: { left: 284 },
    children: [new TextRun({ text: ln.length ? ln : " ", font: "Courier New", size: 19 })],
  }));
  out.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
  return out;
}
function SNIP(file, from, to, inclusiveEnd = false) {
  const lines = fs.readFileSync(ROOT + file, "utf8").split("\n");
  const s = lines.findIndex(l => l.includes(from));
  if (s < 0) throw new Error("snip start yo'q: " + from);
  let e = lines.findIndex((l, i) => i > s && l.includes(to));
  if (e < 0) throw new Error("snip end yo'q: " + to);
  if (inclusiveEnd) e++;
  // umumiy chekinishni olib tashlash
  const sel = lines.slice(s, e);
  const ind = Math.min(...sel.filter(l => l.trim()).map(l => l.match(/^ */)[0].length));
  return sel.map(l => l.slice(ind)).join("\n");
}
const FILE = (file) => fs.readFileSync(ROOT + file, "utf8");

function TAB(key, caption, widths, rows, opts = {}) {
  tabCounter++;
  if (tabNo[key] !== tabCounter) throw new Error(`Jadval tartibi buzildi: ${key}`);
  const bd = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
  const borders = { top: bd, bottom: bd, left: bd, right: bd };
  const total = widths.reduce((a, b) => a + b, 0);
  const mk = (cells, head) => new TableRow({ tableHeader: head, cantSplit: true, children: cells.map((c, i) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders, margins: { top: 40, bottom: 40, left: 80, right: 80 },
    children: [new Paragraph({ alignment: head ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { line: 276 }, children: runs(String(c), { size: 24, run: head ? { bold: true } : {} }) })],
  })) });
  return [
    new Paragraph({ keepNext: true, spacing: { before: 120, after: 60 }, children: runs(`${tabCounter}-jadval. ${caption}`) }),
    new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: rows.map((r, i) => mk(r, i === 0)) }),
    new Paragraph({ spacing: { after: 160 }, children: [] }),
  ];
}
const LINE = (t) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED, indent: { firstLine: 709 }, spacing: { line: 360, after: 0 } });
module.exports = { D, P, H1, H2, H3, FIG, PH, CODE, SNIP, FILE, TAB, declare, runs, fixQuotes, FONT, BODY, LINE };

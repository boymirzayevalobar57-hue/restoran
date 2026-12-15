const fs = require("fs");
const L = require("./lib");
const { D } = L;
const { Document, Packer, Paragraph, TextRun, AlignmentType, Footer, PageNumber, SectionType } = D;
L.declare(
  ["models","flow","er","index","menu","search","add","ordnew","orddet","pytest1","cloud","vm","cicd","docker","actions","arch","states","modern","api","pytest2","microidx","microord","bench"],
  ["svc","variant","files","pick","dockercmd","gh","archtheory","api","bench","cmp","reqs"]
);
const body = [...require("./c1")(), ...require("./c2")(), ...require("./c3")()];
const T = (t, o = {}) => new Paragraph({ alignment: o.al || AlignmentType.CENTER, spacing: { before: o.before || 0, after: o.after || 0, line: 360 }, indent: o.indent, children: [new TextRun({ text: L.fixQuotes(t), font: L.FONT, size: L.BODY, bold: o.bold })] });
const title = [
  T("O‘ZBEKISTON RESPUBLIKASI OLIY TA’LIM, FAN VA INNOVATSIYALAR VAZIRLIGI", { bold: true }),
  T("SAMARQAND DAVLAT UNIVERSITETI", { bold: true, after: 1800 }),
  T("“Bulutli texnologiyalar” fanidan", { bold: true }),
  T("MUSTAQIL ISH", { bold: true, before: 200, after: 400 }),
  T("Mavzu: An’anaviy monolit ilovani bulutli infratuzilmaga joylashtirish, konteynerlashtirish va mikroservis arxitekturasiga o‘tkazish", { bold: true, after: 400 }),
  T("Variant: 5 – Restoran buyurtmalarini boshqarish", { after: 0 }),
  T("Modernizatsiya qilinadigan modul: Buyurtma holatini kuzatish", { after: 2400 }),
  T("Bajardi: ______________________", { al: AlignmentType.LEFT, indent: { left: 4200 } }),
  T("Tekshirdi: _____________________", { al: AlignmentType.LEFT, indent: { left: 4200 }, before: 200 }),
  T("Samarqand – 2026", { before: 1800 }),
];
const concl = [
  new Paragraph({ pageBreakBefore: true, heading: D.HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, spacing: { after: 200, line: 360 }, keepNext: true, children: [new TextRun({ text: "Xulosa", font: L.FONT, size: L.BODY, bold: true })] }),
  L.P("Bajarilgan mustaqil ishda 5-variant bo‘yicha “Restoran buyurtmalarini boshqarish” tizimi uch bosqichda ishlab chiqildi. Birinchi bosqichda Flask va SQLite asosida monolit ilova yaratildi: besh jadvalli baza, menyu va buyurtmalar bo‘yicha CRUD amallari, qidirish, summani hisoblash va veb-interfeys amalga oshirildi; ilova lokal muhitda ishga tushirilib, avtomatik testlar bilan tekshirildi. Bulutga joylashtirishning PaaS (Render) va IaaS (AWS EC2) usullari ko‘rib chiqilib, xizmat modellari taqqoslandi."),
  L.P("Ikkinchi bosqichda ilova uchun Dockerfile va .dockerignore yaratildi, bu ilovaning istalgan muhitda bir xil ishlashini ta’minlaydi; Docker Compose orqali ikkita xizmat birga ishga tushiriladigan bo‘ldi. GitHub Actions yordamida testlash, Docker obrazini qurish va serverga joylashtirish avtomatlashtirildi."),
  L.P("Uchinchi bosqichda monolitdan “Buyurtma holatini kuzatish” moduli alohida mikroservis sifatida ajratildi, monolit unga HTTP REST API orqali API kalit bilan himoyalangan holda murojaat qiladi; shu modulning AWS Lambda asosidagi serverless varianti ham tayyorlandi. O‘lchovlar shuni ko‘rsatdiki, modernizatsiya natijasida javob vaqti taxminan 1,6 baravar, xotira sarfi taxminan 2 baravar ortdi, ammo modulni mustaqil o‘zgartirish, joylashtirish va kengaytirish imkoniyati paydo bo‘ldi. Shuning uchun kichik ilova uchun monolit yetarli, o‘sib boruvchi tizim uchun esa mikroservis yondashuvi maqsadga muvofiq degan xulosaga kelindi."),
  new Paragraph({ pageBreakBefore: true, heading: D.HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, spacing: { after: 200, line: 360 }, keepNext: true, children: [new TextRun({ text: "Adabiyotlar", font: L.FONT, size: L.BODY, bold: true })] }),
  ...[
    "Mell P., Grance T. The NIST Definition of Cloud Computing. NIST Special Publication 800-145. – Gaithersburg: NIST, 2011.",
    "Newman S. Building Microservices: Designing Fine-Grained Systems. 2nd ed. – Sebastopol: O’Reilly Media, 2021.",
    "Lewis J., Fowler M. Microservices: a definition of this new architectural term. – URL: https://martinfowler.com/articles/microservices.html (2014).",
    "Richardson C. Microservices Patterns. – Shelter Island: Manning Publications, 2018.",
    "Docker Documentation. – URL: https://docs.docker.com",
    "GitHub Actions Documentation. – URL: https://docs.github.com/actions",
    "Flask Documentation. – URL: https://flask.palletsprojects.com",
    "AWS Lambda Developer Guide. – URL: https://docs.aws.amazon.com/lambda",
    "Humble J., Farley D. Continuous Delivery. – Boston: Addison-Wesley, 2010.",
    "Fielding R. T. Architectural Styles and the Design of Network-based Software Architectures: PhD dissertation. – University of California, Irvine, 2000.",
  ].map((t, i) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { firstLine: 709 }, spacing: { line: 360 }, children: [new TextRun({ text: `${i + 1}. ${L.fixQuotes(t).replace(/’/g, "'")}`, font: L.FONT, size: L.BODY })] })),
];
const mkFooter = () => new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: L.FONT, size: 24 })] })] });
const page = { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1701, right: 851 } };
const doc = new Document({
  creator: "Mustaqil ish", title: "Bulutli texnologiyalar mustaqil ish - 5-variant",
  styles: {
    default: { document: { run: { font: L.FONT, size: L.BODY } } },
    paragraphStyles: [1, 2, 3].map(n => ({ id: `Heading${n}`, name: `Heading ${n}`, basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: L.FONT, size: L.BODY, bold: true, color: "000000" }, paragraph: { spacing: { before: 120, after: 120 }, keepNext: true, outlineLevel: n - 1 } })),
  },
  sections: [
    { properties: { page }, children: title },
    { properties: { page, type: SectionType.NEXT_PAGE, titlePage: false }, footers: { default: mkFooter() }, children: [...body, ...concl] },
  ],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync("/home/claude/restoran/Mustaqil_ish_5-variant.docx", b); console.log("saved", b.length); });

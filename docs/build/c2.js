const L = require("./lib");
const { P, H1, H2, H3, FIG, PH, CODE, SNIP, FILE, TAB } = L;

module.exports = () => [
  H1("2 Ikkinchi mustaqil ta’lim topshirig‘i: Dasturni istalgan muhitda bir xil ishlashini ta’minlash va kodni avtomatik ravishda serverga yetkazib berish jarayonini yo‘lga qo‘yish"),

  H2("2.1 Reja"),
  P("1) Virtualizatsiya va konteynerlashtirish tushunchasi, virtual mashina bilan konteynerning farqi."),
  P("2) Docker asosiy tushunchalari: obraz, konteyner, Dockerfile, reyestr, volume, Docker Compose."),
  P("3) CI/CD tushunchasi va GitHub Actions elementlari."),
  P("4) Monolit ilova uchun Dockerfile va .dockerignore yaratish, konteynerni ishga tushirish."),
  P("5) GitHub Actions orqali avtomatik test, build (Docker obrazi) va deploy jarayonini tashkil etish."),

  H2("2.2 Nazariy ma’lumot"),
  H3("2.2.1 Virtualizatsiya va konteynerlar"),
  P("“Mening kompyuterimda ishlayapti, serverda ishlamayapti” muammosi dasturiy ta’minot ishlab chiqishdagi eng keng tarqalgan muammolardan biri. Sababi – turli muhitlarda Python versiyasi, kutubxonalar va tizim sozlamalarining farq qilishi. Bu muammoni hal qilish uchun ilova o‘zi ishlaydigan muhit bilan birga paketlanadi."),
  P("Virtual mashina (VM) yondashuvida gipervizor ustida har bir ilova uchun to‘liq operatsion tizim (Guest OS) ishga tushiriladi, shuning uchun VM katta hajmli (gigabaytlar) va sekin ishga tushadi. Konteyner esa host operatsion tizimi yadrosidan (kernel) birgalikda foydalanadi, o‘ziga faqat ilovani va uning kutubxonalarini oladi; hajmi megabaytlarda o‘lchanadi va soniyalarda ishga tushadi ({fig:vm}). Konteynerlar bir-biridan namespace va cgroups mexanizmlari orqali ajratilgan bo‘ladi [5]."),
  ...FIG("vm", "fig_vm_vs_container.png", "Virtual mashina va konteyner arxitekturalarining taqqoslanishi", 520, 440),

  H3("2.2.2 Docker asosiy tushunchalari"),
  P("Docker – konteynerlarni yaratish, tarqatish va ishga tushirish platformasi. **Dockerfile** – obrazni qanday qurishni bosqichma-bosqich tavsiflovchi matnli fayl. **Obraz (image)** – ilova va uning muhitidan iborat o‘zgarmas shablon; u qatlamlardan (layer) tuziladi, har bir Dockerfile buyrug‘i bitta qatlam hosil qiladi. **Konteyner** – obrazning ishlayotgan nusxasi. **Reyestr (registry)** – obrazlar saqlanadigan ombor (Docker Hub, GitHub Container Registry). **Volume** – konteyner o‘chirilganda ham ma’lumotlar saqlanib qolishi uchun doimiy saqlash joyi. **.dockerignore** – obraz qurishda kontekstga kirmaydigan fayllar ro‘yxati (parollar, kesh, testlar), u obraz hajmini kamaytiradi va maxfiy ma’lumotlar sizib chiqishining oldini oladi. **Docker Compose** – bir nechta konteynerni bitta YAML fayl orqali boshqarish vositasi."),
  ...TAB("dockercmd", "Docker da eng ko‘p ishlatiladigan buyruqlar", [4100, 5254], [
    ["Buyruq", "Vazifasi"],
    ["docker build -t nom .", "Dockerfile asosida obraz qurish"],
    ["docker run -p 5000:5000 nom", "Obrazdan konteyner ishga tushirish (port ochish)"],
    ["docker ps", "Ishlayotgan konteynerlar ro‘yxati"],
    ["docker logs <id>", "Konteyner jurnalini ko‘rish"],
    ["docker stop <id>", "Konteynerni to‘xtatish"],
    ["docker compose up -d", "Compose fayldagi barcha xizmatlarni fonda ishga tushirish"],
  ]),

  H3("2.2.3 CI/CD va GitHub Actions"),
  P("**CI (Continuous Integration)** – dasturchilar kodni umumiy repozitoriyga tez-tez qo‘shadi, har bir qo‘shimchada avtomatik tarzda test va build bajariladi, shuning uchun xatolar erta aniqlanadi. **CD (Continuous Delivery/Deployment)** – tekshiruvdan o‘tgan kod avtomatik ravishda serverga yetkazib beriladi [9]. Natijada qo‘lda bajariladigan, xatoga moyil ishlar (fayl ko‘chirish, serverni qayta ishga tushirish) bartaraf etiladi."),
  P("GitHub Actions – GitHub ichiga o‘rnatilgan avtomatlashtirish xizmati. Jarayon `.github/workflows/` papkasidagi YAML faylda tavsiflanadi. Asosiy tushunchalari {tab:gh}da keltirilgan. Quyidagi {fig:cicd}da ushbu ishda qo‘llangan jarayon ko‘rsatilgan: `git push` bajarilgach avval testlar ishlaydi, ular muvaffaqiyatli o‘tsagina Docker obrazi quriladi va reyestrga joylanadi, so‘ng server yangi obrazni tortib olib ishga tushiradi [6]."),
  ...TAB("gh", "GitHub Actions asosiy tushunchalari", [2300, 7054], [
    ["Tushuncha", "Ma’nosi"],
    ["Workflow", "Avtomatik jarayonning to‘liq tavsifi (YAML fayl)"],
    ["Event (on)", "Jarayonni boshlovchi hodisa: push, pull_request va h.k."],
    ["Job", "Bir runner da bajariladigan qadamlar to‘plami; `needs` orqali ketma-ketlik beriladi"],
    ["Step", "Jobning alohida qadami: buyruq (`run`) yoki tayyor action (`uses`)"],
    ["Runner", "Jobni bajaradigan virtual mashina (ubuntu-latest)"],
    ["Secrets", "Shifrlangan maxfiy qiymatlar (server paroli, SSH kalit); kodda ochiq yozilmaydi"],
  ]),
  ...FIG("cicd", "fig_cicd.png", "CI/CD jarayoni: test, build va deploy bosqichlari", 600, 220),

  H2("2.3 Amaliy qism"),
  H3("2.3.1 Dockerfile yaratish va izohlash"),
  P("Monolit ilova uchun Dockerfile `monolith` papkasida joylashgan. Uning har bir qatori vazifasi quyida izohlangan."),
  ...CODE(FILE("monolith/Dockerfile")),
  P("`FROM python:3.12-slim` – asos sifatida Python 3.12 ning yengil (slim) obrazi olinadi, bu yakuniy obraz hajmini kamaytiradi. `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1` – .pyc fayllar yaratilmaydi va chiqish jurnali buferlanmasdan darhol ko‘rinadi. `WORKDIR /app` – konteyner ichidagi ishchi papka. `COPY requirements.txt .` va `RUN pip install` avval alohida bajariladi: kutubxonalar ro‘yxati o‘zgarmasa Docker bu qatlamni keshdan oladi va keyingi build tezlashadi. `COPY . .` – ilova kodi nusxalanadi (.dockerignore dagi fayllar kirmaydi)."),
  P("Xavfsizlik uchun `useradd` bilan oddiy foydalanuvchi yaratilib, ilova `USER appuser` huquqi bilan ishga tushadi (root emas). `/data` papkasi baza fayli uchun ajratilgan va volume sifatida ulanadi. `ENV DATABASE_PATH=/data/restoran.db` bazaning joyini ko‘rsatadi, `EXPOSE 5000` ilova portini e’lon qiladi. `CMD [\"gunicorn\", ...]` – konteyner ishga tushganda production server Gunicorn 2 ta worker bilan ishga tushadi (Flask ning ichki serveri production uchun mo‘ljallanmagan)."),

  H3("2.3.2 .dockerignore fayli"),
  ...CODE(FILE("monolith/.dockerignore")),
  P("Faylda Python keshi (`__pycache__`, `*.pyc`), lokal bazalar (`*.db`), maxfiy `.env` fayli, git tarixi (`.git`), testlar va virtual muhit (`venv`) obrazdan chiqarib tashlangan. Bu obraz hajmini kamaytiradi va lokal parol yoki bazaning tasodifan obrazga tushib qolishining oldini oladi."),

  H3("2.3.3 Obrazni qurish va konteynerni ishga tushirish"),
  P("Terminalda (VS Code ichida) quyidagi buyruqlar bajariladi. Birinchi buyruq obrazni quradi, ikkinchisi konteynerni ishga tushiradi: `-p 5000:5000` konteyner portini kompyuter portiga ulaydi, `-e` maxfiy kalitni muhit o‘zgaruvchisi sifatida beradi, `-v` volume orqali bazani konteynerdan tashqarida saqlaydi."),
  ...CODE("cd monolith\ndocker build -t restoran-monolith .\ndocker run -d -p 5000:5000 -e SECRET_KEY=maxfiy-kalit -v restoran-data:/data --name restoran restoran-monolith\ndocker ps\ndocker logs restoran"),
  P("Konteyner ishga tushgach brauzerda http://localhost:5000 ochiladi. Konteyner o‘chirilib qayta yaratilsa ham, volume tufayli buyurtmalar saqlanib qoladi."),
  ...PH("docker", "Docker obrazi qurilishi va konteynerning ishlashi (docker build, docker ps)", "terminalda `docker build` va `docker ps` natijasi"),
  P("Ikkala xizmatni (monolit va mikroservis) bitta buyruq bilan ishga tushirish uchun `docker-compose.yml` yaratilgan:"),
  ...CODE(FILE("docker-compose.yml")),
  P("Bu yerda `build` har bir xizmat papkasidagi Dockerfile ni ko‘rsatadi, `environment` orqali xizmatlar orasidagi manzil (`http://status-service:5001`) va API kaliti beriladi, `volumes` ma’lumotlarni saqlaydi, `depends_on` esa monolit xizmatidan oldin holat xizmati ishga tushishini ta’minlaydi. Compose tarmog‘ida xizmatlar bir-biriga nomi bo‘yicha murojaat qiladi. Ishga tushirish: `docker compose up -d --build`."),

  H3("2.3.4 GitHub Actions orqali CI/CD jarayoni"),
  P("Jarayon `.github/workflows/ci-cd.yml` faylida tavsiflangan va uchta job dan iborat. Fayl qismlarga bo‘lib izohlanadi."),
  P("**Ishga tushish shartlari.** Jarayon `main` tarmog‘iga har bir `push` va `pull_request` da boshlanadi."),
  ...CODE(SNIP(".github/workflows/ci-cd.yml", "name: CI-CD", "jobs:")),
  P("**1-job: test.** `matrix` yordamida bir xil qadamlar ikkala xizmat (`monolith` va `status-service`) uchun parallel bajariladi. Qadamlar: kodni yuklab olish (`actions/checkout`), Python 3.12 ni o‘rnatish (pip keshi bilan), kutubxonalarni o‘rnatish va `pytest` ni ishga tushirish. Biror test muvaffaqiyatsiz bo‘lsa, keyingi joblar bajarilmaydi."),
  ...CODE(SNIP(".github/workflows/ci-cd.yml", "  test:", "  build:")),
  P("**2-job: build.** `needs: test` sharti testlar o‘tgandan so‘ng ishga tushishini bildiradi; `if` sharti esa faqat `main` tarmog‘iga push bo‘lganda obraz qurishni belgilaydi. `docker/login-action` GitHub Container Registry (GHCR) ga standart `GITHUB_TOKEN` bilan kiradi, `docker/build-push-action` esa har bir xizmat obrazini quradi va reyestrga yuklaydi."),
  ...CODE(SNIP(".github/workflows/ci-cd.yml", "  build:", "  deploy:")),
  P("**3-job: deploy.** Build tugagach server SSH orqali boshqariladi: yangi obrazlar tortib olinadi (`docker compose pull`) va xizmatlar qayta ishga tushiriladi (`docker compose up -d`). Server manzili, foydalanuvchi nomi va SSH kaliti kodda emas, GitHub repozitoriyning Settings → Secrets and variables → Actions bo‘limida `SERVER_HOST`, `SERVER_USER`, `SERVER_SSH_KEY` nomlari bilan saqlanadi."),
  ...CODE((() => { const t = FILE(".github/workflows/ci-cd.yml").split("\n"); return t.slice(t.findIndex(l => l.startsWith("  deploy:"))).join("\n"); })()),
  P("Serverda (masalan, AWS EC2 da) bir marta Docker o‘rnatiladi, `~/restoran` papkasiga `docker-compose.yml` va `.env` fayllari joylanadi. Shundan so‘ng har bir `git push` kodni avtomatik tekshiradi, obrazni yangilaydi va serverga yetkazadi. Jarayon bajarilishini repozitoriyning Actions bo‘limida kuzatish mumkin; muvaffaqiyatli bajarilgan job yashil belgi bilan ko‘rsatiladi."),
  ...PH("actions", "GitHub Actions bo‘limida jarayonning muvaffaqiyatli bajarilishi", "repozitoriyingizdagi Actions sahifasi (yashil belgili test, build, deploy joblari)"),
  P("Testlar avtomatlashtirishning asosi hisoblanadi, shuning uchun ular CI da ham, lokal muhitda ham bir xil buyruq (`python -m pytest`) bilan ishga tushiriladi ({fig:pytest1} 1-bo‘limda keltirilgan)."),
];

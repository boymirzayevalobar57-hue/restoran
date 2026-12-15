import subprocess, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
IMG = "/home/claude/restoran/docs/img/"
FONT = 'fontname="DejaVu Sans"'

def dot(name, src):
    p = f"/home/claude/restoran/docs/dot/{name}.dot"
    open(p, "w").write(src)
    subprocess.run(["dot", "-Tpng", "-Gdpi=170", p, "-o", IMG + name + ".png"], check=True)

BASE = f'graph [{FONT} pad=0.2 bgcolor=white]; node [{FONT} shape=box style="rounded,filled" fillcolor="#eef3fb" color="#4a6fa5" fontsize=12]; edge [{FONT} fontsize=10 color="#555555"];'

# 1. Lokal -> bulut jarayoni
dot("fig_deploy_flow", f'''digraph G {{ rankdir=LR; {BASE}
a [label="Lokal muhit\\n(kompyuter, SQLite)"]; b [label="Kodni GitHub'ga\\nyuklash"]; c [label="Bulut platformasi\\n(AWS / Render)"];
d [label="Environment variables\\n(SECRET_KEY, DATABASE_PATH)" fillcolor="#fff4d6" color="#b58900"];
e [label="Gunicorn bilan ishga tushirish\\n(public URL)"]; f [label="Brauzerda tekshirish\\n(/health, asosiy sahifa)" fillcolor="#e3f4e6" color="#3a8a4a"];
a->b->c->e->f; d->c; }}''')

# 2. Restoran monolit arxitekturasi
dot("fig_monolith", f'''digraph G {{ rankdir=TB; {BASE} compound=true;
user [label="Foydalanuvchi (brauzer)" shape=ellipse fillcolor="#ffffff"];
subgraph cluster_m {{ label="Yagona jarayon: Flask monolit ilova"; labeljust=l; style="rounded"; color="#7a2e1d"; fontname="DejaVu Sans";
 menu [label="Menyu moduli\\n(CRUD, qidirish)"]; ord [label="Buyurtmalar moduli\\n(yaratish, hisob-kitob)"]; st [label="Buyurtma holatini\\nkuzatish moduli" fillcolor="#fde2dd" color="#b3261e"]; ui [label="Jinja2 shablonlar\\n(web interfeys)"]; }}
db [label="SQLite bazasi\\ncategories, menu_items, orders,\\norder_items, status_history" shape=cylinder fillcolor="#e3f4e6" color="#3a8a4a"];
user->ui; ui->menu; ui->ord; ord->st; menu->db; ord->db; st->db; }}''')

# 3. ER diagramma
dot("fig_er", f'''digraph G {{ rankdir=LR; {BASE} node [shape=plain];
cat [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" bgcolor="#eef3fb"><tr><td bgcolor="#4a6fa5"><font color="white"><b>categories</b></font></td></tr><tr><td align="left">id (PK)</td></tr><tr><td align="left">name</td></tr></table>>];
mi [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" bgcolor="#eef3fb"><tr><td bgcolor="#4a6fa5"><font color="white"><b>menu_items</b></font></td></tr><tr><td align="left">id (PK)</td></tr><tr><td align="left">name</td></tr><tr><td align="left">price</td></tr><tr><td align="left">category_id (FK)</td></tr></table>>];
oi [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" bgcolor="#eef3fb"><tr><td bgcolor="#4a6fa5"><font color="white"><b>order_items</b></font></td></tr><tr><td align="left">id (PK)</td></tr><tr><td align="left">order_id (FK)</td></tr><tr><td align="left">menu_item_id (FK)</td></tr><tr><td align="left">qty</td></tr></table>>];
o [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" bgcolor="#eef3fb"><tr><td bgcolor="#4a6fa5"><font color="white"><b>orders</b></font></td></tr><tr><td align="left">id (PK)</td></tr><tr><td align="left">table_no</td></tr><tr><td align="left">created_at</td></tr></table>>];
sh [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" bgcolor="#fde2dd"><tr><td bgcolor="#b3261e"><font color="white"><b>status_history</b></font></td></tr><tr><td align="left">id (PK)</td></tr><tr><td align="left">order_id</td></tr><tr><td align="left">status</td></tr><tr><td align="left">changed_at</td></tr></table>>];
cat->mi [label="1 : N"]; mi->oi [label="1 : N"]; o->oi [label="1 : N"]; o->sh [label="1 : N"]; }}''')

# 4. VM vs Docker
dot("fig_vm_vs_container", f'''digraph G {{ rankdir=TB; {BASE} node [shape=box style=filled];
subgraph cluster_vm {{ label="Virtual mashina (VM)"; style=rounded; color="#4a6fa5";
 v1 [label="Ilova A + kutubxonalar\\nGuest OS (to'liq)" fillcolor="#eef3fb"]; v2 [label="Ilova B + kutubxonalar\\nGuest OS (to'liq)" fillcolor="#eef3fb"];
 hv [label="Gipervizor" fillcolor="#d9e2f3"]; hos1 [label="Host OS + hardware" fillcolor="#c5d3ec"]; v1->hv; v2->hv; hv->hos1; }}
subgraph cluster_c {{ label="Konteyner (Docker)"; style=rounded; color="#3a8a4a";
 c1 [label="Ilova A + kutubxonalar" fillcolor="#e3f4e6"]; c2 [label="Ilova B + kutubxonalar" fillcolor="#e3f4e6"];
 de [label="Docker Engine" fillcolor="#cfeacf"]; hos2 [label="Host OS + hardware" fillcolor="#b9dcb9"]; c1->de; c2->de; de->hos2; }} }}''')

# 5. CI/CD pipeline
dot("fig_cicd", f'''digraph G {{ rankdir=LR; {BASE}
dev [label="Dasturchi\\ngit push" shape=ellipse fillcolor="#ffffff"]; gh [label="GitHub\\nrepozitoriy"];
t [label="1. Test\\n(pytest)" fillcolor="#fff4d6" color="#b58900"]; b [label="2. Build\\n(Docker obraz)" fillcolor="#fff4d6" color="#b58900"];
r [label="GHCR\\nreyestri"]; d [label="3. Deploy\\n(SSH + docker compose)" fillcolor="#e3f4e6" color="#3a8a4a"]; s [label="Server\\n(ishlab turgan ilova)" shape=ellipse fillcolor="#ffffff"];
subgraph cluster_a {{ label="GitHub Actions workflow"; style=dashed; color="#888888"; fontname="DejaVu Sans"; t->b->d; }}
dev->gh->t; b->r [style=dashed]; r->d [style=dashed]; d->s; }}''')

# 6. Monolit vs Mikroservis vs Serverless
dot("fig_arch_compare", f'''digraph G {{ rankdir=TB; {BASE} node [shape=box style="rounded,filled"];
subgraph cluster_1 {{ label="Monolit"; style=rounded; color="#7a2e1d"; m [label="Yagona ilova:\\nmenyu + buyurtma + holat" fillcolor="#fde2dd"]; mdb [label="Umumiy baza" shape=cylinder fillcolor="#e3f4e6"]; m->mdb; }}
subgraph cluster_2 {{ label="Mikroservislar"; style=rounded; color="#4a6fa5"; a [label="Servis A\\n(menyu)" fillcolor="#eef3fb"]; b [label="Servis B\\n(buyurtma)" fillcolor="#eef3fb"]; c [label="Servis C\\n(holat)" fillcolor="#eef3fb"]; adb [label="DB A" shape=cylinder fillcolor="#e3f4e6"]; bdb [label="DB B" shape=cylinder fillcolor="#e3f4e6"]; cdb [label="DB C" shape=cylinder fillcolor="#e3f4e6"]; a->adb; b->bdb; c->cdb; b->c [label="REST"]; b->a [label="REST"]; }}
subgraph cluster_3 {{ label="Serverless (FaaS)"; style=rounded; color="#b58900"; gw [label="API Gateway" fillcolor="#fff4d6"]; f1 [label="Lambda\\nfunksiya 1" fillcolor="#fff4d6"]; f2 [label="Lambda\\nfunksiya 2" fillcolor="#fff4d6"]; dy [label="DynamoDB" shape=cylinder fillcolor="#e3f4e6"]; gw->f1; gw->f2; f1->dy; f2->dy; }} }}''')

# 7. Modernizatsiyadan keyingi arxitektura
dot("fig_modernized", f'''digraph G {{ rankdir=LR; {BASE}
user [label="Foydalanuvchi" shape=ellipse fillcolor="#ffffff"];
subgraph cluster_m {{ label="Monolit ilova (Flask, :5000)"; style=rounded; color="#7a2e1d"; fontname="DejaVu Sans"; menu [label="Menyu moduli"]; ord [label="Buyurtmalar moduli"]; cl [label="status_remote.py\\n(REST mijoz)" fillcolor="#fde2dd" color="#b3261e"]; ord->cl; }}
subgraph cluster_s {{ label="Mikroservis: status-service (Flask, :5001)"; style=rounded; color="#3a8a4a"; fontname="DejaVu Sans"; api [label="REST API\\n/api/status" fillcolor="#e3f4e6" color="#3a8a4a"]; sdb [label="status.db" shape=cylinder fillcolor="#e3f4e6" color="#3a8a4a"]; api->sdb; }}
mdb [label="restoran.db\\n(menu, orders...)" shape=cylinder fillcolor="#e3f4e6" color="#3a8a4a"];
lam [label="Muqobil: AWS Lambda\\n+ API Gateway + DynamoDB" fillcolor="#fff4d6" color="#b58900" style="rounded,filled,dashed"];
user->menu; user->ord; menu->mdb; ord->mdb; cl->api [label="HTTP + X-API-Key\\nJSON"]; api->lam [style=dashed arrowhead=none label="almashtirish mumkin"]; }}''')

# 8. Buyurtma holati diagrammasi
dot("fig_states", f'''digraph G {{ rankdir=LR; {BASE} node [shape=box];
y [label="yangi" fillcolor="#cfe2ff"]; p [label="tayyorlanmoqda" fillcolor="#fff3cd"]; t [label="tayyor" fillcolor="#d1e7dd"]; v [label="yetkazildi" fillcolor="#b7e4c7"]; k [label="bekor" fillcolor="#f8d7da"];
y->p; p->t; t->v; y->k; p->k; }}''')

# 9. Mas'uliyat taqsimoti (IaaS/PaaS/SaaS)
layers = ["Ilova (kod)", "Ma'lumotlar", "Runtime / middleware", "Operatsion tizim", "Virtualizatsiya", "Server va tarmoq (hardware)"]
models = ["Lokal (On-premises)", "IaaS", "PaaS", "SaaS"]
mine = {0: [1]*6, 1: [1,1,1,1,0,0], 2: [1,1,0,0,0,0], 3: [0,0,0,0,0,0]}
fig, ax = plt.subplots(figsize=(10, 5.2))
for j, m in enumerate(models):
    ax.text(j + 0.5, len(layers) + 0.35, m, ha="center", va="center", fontsize=12, weight="bold")
    for i, l in enumerate(layers):
        y = len(layers) - 1 - i
        own = mine[j][i]
        ax.add_patch(Rectangle((j + 0.04, y + 0.04), 0.92, 0.92, color="#f4b183" if own else "#9dc3e6"))
        ax.text(j + 0.5, y + 0.5, "Siz boshqarasiz" if own else "Provayder", ha="center", va="center", fontsize=9)
for i, l in enumerate(layers):
    ax.text(-0.08, len(layers) - 1 - i + 0.5, l, ha="right", va="center", fontsize=10)
ax.set_xlim(-2.2, 4); ax.set_ylim(0, len(layers) + 0.8); ax.axis("off")
plt.tight_layout(); plt.savefig(IMG + "fig_service_models.png", dpi=170); plt.close()

# 10. Benchmark
labels = ["GET / (ms)", "POST /orders/new (ms)"]
mono = [3.1, 4.4]; micro = [4.9, 7.3]
fig, axs = plt.subplots(1, 2, figsize=(10, 4))
x = range(2); w = 0.35
axs[0].bar([i - w/2 for i in x], mono, w, label="Monolit", color="#7a2e1d"); axs[0].bar([i + w/2 for i in x], micro, w, label="Monolit + mikroservis", color="#4a6fa5")
axs[0].set_xticks(list(x)); axs[0].set_xticklabels(labels); axs[0].set_ylabel("O'rtacha javob vaqti, ms"); axs[0].legend()
for i in x:
    axs[0].text(i - w/2, mono[i] + 0.1, mono[i], ha="center"); axs[0].text(i + w/2, micro[i] + 0.1, micro[i], ha="center")
axs[1].bar(["Monolit", "Monolit + mikroservis"], [95.3, 196.3], color=["#7a2e1d", "#4a6fa5"]); axs[1].set_ylabel("Xotira (RSS), MB")
for i, v in enumerate([95.3, 196.3]): axs[1].text(i, v + 2, v, ha="center")
for a in axs: a.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig(IMG + "fig_benchmark.png", dpi=170); plt.close()
print("ok")

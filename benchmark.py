"""Monolit va mikroservisli variantning javob vaqti va xotira sarfini taqqoslash."""
import statistics, sys, time
import psutil, requests


def rss_mb(pids):
    total = 0
    for pid in pids:
        try:
            p = psutil.Process(pid)
            for q in [p] + p.children(recursive=True):
                total += q.memory_info().rss
        except psutil.NoSuchProcess:
            pass
    return total / 1024 / 1024


def measure(base, n=100):
    # 30 ta buyurtma tayyorlash
    for i in range(30):
        requests.post(base + "/orders/new", data={"table_no": i % 10 + 1, "qty_1": 1, "qty_3": 2}, allow_redirects=False)
    get_t, post_t = [], []
    for _ in range(n):
        t = time.perf_counter(); requests.get(base + "/"); get_t.append((time.perf_counter() - t) * 1000)
    for i in range(n):
        t = time.perf_counter()
        requests.post(base + "/orders/new", data={"table_no": 1, "qty_2": 1}, allow_redirects=False)
        post_t.append((time.perf_counter() - t) * 1000)
    return statistics.mean(get_t), statistics.median(get_t), statistics.mean(post_t)


if __name__ == "__main__":
    base = sys.argv[1]
    pids = [int(x) for x in sys.argv[2].split(",")]
    g_mean, g_med, p_mean = measure(base)
    print(f"GET_MEAN={g_mean:.1f} GET_MEDIAN={g_med:.1f} POST_MEAN={p_mean:.1f} RSS_MB={rss_mb(pids):.1f}")

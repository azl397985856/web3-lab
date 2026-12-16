"""抽样估算以太坊全网有多少个活跃验证者、押了多少 ETH。

没有免费的接口直接给出这两个数。这里的做法是：从公共信标节点按编号随机抽验证者，
用样本里活跃验证者的占比和平均有效余额，去推全网的情况。默认抽 8 万个，两三分钟跑完。

需要联网。要走代理的话，先设好 https_proxy 环境变量。
运行：python3 estimate_stake.py [--sample 80000]
"""
import argparse
import json
import random
import urllib.request
from concurrent.futures import ThreadPoolExecutor

NODE = "https://ethereum-beacon-api.publicnode.com"
GWEI = 10 ** 9
CHUNK = 150        # 接口一次最多查这么多，再多会报 414


def get(path):
    with urllib.request.urlopen(NODE + path, timeout=90) as response:
        return json.load(response)["data"]


def registry_length():
    """验证者的总个数（包括已经退出的）。编号是连续的，二分找第一个不存在的编号"""
    def exists(index):
        return len(get(f"/eth/v1/beacon/states/head/validators?id={index}")) > 0

    low, high = 1, 8_000_000
    while high - low > 1:
        middle = (low + high) // 2
        if exists(middle):
            low = middle
        else:
            high = middle
    return high


def fetch(chunk):
    data = get("/eth/v1/beacon/states/head/validators?id=" + ",".join(map(str, chunk)))
    return [(item["status"].startswith("active"), int(item["validator"]["effective_balance"]))
            for item in data]


def sample(indices):
    with ThreadPoolExecutor(8) as pool:
        return [row for rows in pool.map(fetch, chunks(indices)) for row in rows]


def chunks(indices):
    return [indices[i:i + CHUNK] for i in range(0, len(indices), CHUNK)]


def estimate(total, rows):
    """返回 (活跃验证者数, 活跃有效余额 ETH, 95% 区间)"""
    active_share = sum(is_active for is_active, _ in rows) / len(rows)
    staked_gwei = [balance if is_active else 0 for is_active, balance in rows]   # 不活跃的记 0
    eth_per_index = sum(staked_gwei) / len(rows) / GWEI     # 平均每个编号名下有多少活跃的 ETH
    rng = random.Random(1)      # 有放回地重抽样本 300 次，取 2.5% 和 97.5% 分位作区间
    resampled = sorted(
        sum(rng.choices(staked_gwei, k=len(rows))) / len(rows) * total / GWEI for _ in range(300))
    return (round(total * active_share), round(total * eth_per_index),
            (round(resampled[7]), round(resampled[292])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", type=int, default=80_000)
    args = parser.parse_args()
    total = registry_length()
    print(f"验证者总个数（含已退出）：{total}")
    rng = random.Random(20261216)
    rows = sample(rng.sample(range(total), args.sample))
    validators, staked, (low, high) = estimate(total, rows)
    print(f"抽样 {len(rows)} 个：活跃验证者约 {validators:,} 个")
    print(f"全网质押约 {staked / 1e4:,.0f} 万 ETH（95% 区间 {low / 1e4:,.0f} 万到 {high / 1e4:,.0f} 万）")

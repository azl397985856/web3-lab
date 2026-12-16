import math

EPOCHS_PER_YEAR = 365 * 24 * 60 * 60 // (32 * 12)   # 82125


def base_reward(total_staked_eth):
    """满勤验证者每个 epoch 的基础奖励（ETH），按 32 ETH 有效余额算"""
    return 32 * 10**9 * 64 // math.isqrt(int(total_staked_eth * 10**9)) / 10**9


def apr(total_staked_eth):
    """满勤年化：每个 epoch 拿 1 个基础奖励，一年 82125 个"""
    return base_reward(total_staked_eth) * EPOCHS_PER_YEAR / 32


for s in (10_000_000, 20_000_000, 35_000_000, 44_000_000, 70_000_000):
    print(f"全网质押 {s // 10_000:>5} 万 ETH：每个 epoch {base_reward(s) * 10**9:5.0f} gwei，"
          f"年化 {apr(s):.2%}")

print(f"质押量翻 4 倍，年化变成原来的 {apr(40_000_000) / apr(10_000_000):.2f} 倍")


def block_reward(total_staked_eth):
    """出一个块的打包奖励：把这个 slot 里投票者奖励的 1/7 给出块人"""
    voters = total_staked_eth / 32 / 32     # 一个 slot 里投票的人数（按 32 ETH 折算）
    return voters * base_reward(total_staked_eth) * (54 / 64) / 7


S = 44_000_000
print(f"全网质押 4400 万 ETH：出一个块的打包奖励约 {block_reward(S):.3f} ETH，"
      f"每 32 ETH 平均 {S / 32 / (EPOCHS_PER_YEAR * 32):.2f} 年轮到一次")

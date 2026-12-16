"""被罚没之后扣多少钱（以太坊主网 2025 年 5 月 Pectra 升级之后的规则）。

- 当场扣：有效余额 ÷ 4096
- 约 36 天后再扣一笔关联惩罚：有效余额 × min(3 × 窗口内被罚的押金占全网的比例, 1)
- 举报奖：有效余额 ÷ 4096，其中 1/8 归打包的出块人
运行：python3 penalties.py
"""

EPOCHS_PER_SLASHINGS_VECTOR = 8192      # 罚没记录保留的 epoch 数，约 36 天
MIN_SLASHING_PENALTY_QUOTIENT = 4096
PROPORTIONAL_SLASHING_MULTIPLIER = 3
PROPOSER_WEIGHT, WEIGHT_DENOMINATOR = 8, 64
MINUTES_PER_EPOCH = 32 * 12 / 60


def initial_penalty(effective_balance):
    """被罚没时当场扣的钱（ETH）"""
    return effective_balance / MIN_SLASHING_PENALTY_QUOTIENT


def correlation_penalty(effective_balance, slashed_share):
    """约 36 天后再扣的钱（ETH）。slashed_share：窗口内被罚的押金占全网的比例"""
    return effective_balance * min(PROPORTIONAL_SLASHING_MULTIPLIER * slashed_share, 1)


def whistleblower_reward(effective_balance):
    """举报奖一共多少（ETH），其中归打包出块人的部分是多少（ETH）"""
    reward = effective_balance / MIN_SLASHING_PENALTY_QUOTIENT
    return reward, reward * PROPOSER_WEIGHT / WEIGHT_DENOMINATOR


if __name__ == "__main__":
    balance = 32
    print(f"当场扣 {initial_penalty(balance):.4f} ETH（Pectra 之前是 {balance / 32:.0f} ETH）")
    days = EPOCHS_PER_SLASHINGS_VECTOR * MINUTES_PER_EPOCH / 1440
    print(f"强制退出，至少 {EPOCHS_PER_SLASHINGS_VECTOR} 个 epoch（{days:.1f} 天）后才能取")
    for name, share in (("只有你一个", 32 / 44_000_000), ("占全网 1%", 0.01),
                        ("占全网 10%", 0.10), ("占全网 1/3", 1 / 3)):
        print(f"窗口内被罚的押金{name}：再扣 {correlation_penalty(balance, share):.4f} ETH")
    reward, proposer = whistleblower_reward(balance)
    print(f"举报奖 {reward:.4f} ETH，其中归出块人 {proposer:.4f} ETH")

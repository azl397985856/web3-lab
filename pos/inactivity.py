"""不活跃惩罚：最终确定停摆的时候一直离线，余额会怎么变。

规则（以太坊主网 2026 年 12 月）：
- 不活跃分数每个 epoch 加 4
- 罚款 = 有效余额 × 分数 ÷ (4 × 2^24)
- 余额比有效余额低 0.25 ETH 以上时，有效余额每个 epoch 下调 1 ETH
- 有效余额扣到 16 ETH，验证者被清退
运行：python3 inactivity.py
"""

GWEI = 10 ** 9
EPOCHS_PER_DAY = 24 * 3600 // (32 * 12)   # 225


def leak(days):
    """返回 (每个 epoch 末对应的天数, 对应亏掉的本金百分比, 被清退时的天数)"""
    balance, effective = 32 * GWEI, 32 * GWEI
    score, xs, ys, ejected = 0, [0.0], [0.0], None
    for epoch in range(1, int(days * EPOCHS_PER_DAY) + 1):
        score += 4
        balance -= effective * score // (4 * 2 ** 24)
        if balance < effective - GWEI // 4:
            effective -= GWEI
        if ejected is None and effective <= 16 * GWEI:
            ejected = epoch / EPOCHS_PER_DAY
        xs.append(epoch / EPOCHS_PER_DAY)
        ys.append(100 * (1 - balance / (32 * GWEI)))
    return xs, ys, ejected


if __name__ == "__main__":
    xs, ys, ejected = leak(days=28)
    for day in (1, 3, 7, 10, 14, 18, 21, 28):
        print(f"离线 {day:2d} 天，亏掉本金的 {ys[day * EPOCHS_PER_DAY]:.1f}%")
    print(f"余额扣到 16 ETH 被清退：约第 {ejected:.1f} 天")

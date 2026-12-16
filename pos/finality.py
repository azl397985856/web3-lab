def run_finality(turnout, first_epoch=100):
    """
    turnout：每个 epoch 实际收到的票，占全网押金的比例
    justified：最新的被确认的 checkpoint；finalized：最新的最终确定的 checkpoint
    """
    justified, finalized = first_epoch - 1, None   # 假设第 99 个 checkpoint 已经确认
    for i, share in enumerate(turnout):
        epoch = first_epoch + i
        if share > 2 / 3:                            # 规则 1：这个 epoch 的票超过了 2/3
            finalized, justified = justified, epoch  # 规则 2：上一个被确认的随之最终确定
            note = f"确认 {epoch}"
            if i > 0:
                note += f"，最终确定 {finalized}"
        else:
            note = "票不够，没有确认"
        print(f"epoch {epoch}  收到 {share:.0%} 的票  {note}")


print("情况一：大家都在线")
run_finality([1.0, 1.0, 1.0, 1.0])

print("\n情况二：从第 102 个 epoch 起，10 个人里有 4 个掉线")
run_finality([1.0, 1.0, 0.6, 0.6, 0.6, 1.0])

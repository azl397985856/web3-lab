from dataclasses import dataclass


@dataclass(frozen=True)
class Vote:
    source: int      # 起点：上一个已经被确认的 epoch
    target: int      # 终点：这次要确认的 epoch
    head: str = ""   # 链头：我认为的主链最后一个块


def is_slashable(a: Vote, b: Vote) -> bool:
    """同一个验证者的两张票放在一起，算不算可罚没"""
    return (
        a != b and a.target == b.target                    # 双投票
        or a.source < b.source and b.target < a.target     # 环绕投票：a 包住 b
        or b.source < a.source and a.target < b.target     # 环绕投票：b 包住 a
    )


v = Vote(90, 100, "X")
cases = [
    ("双投票：终点相同，起点不同", v, Vote(91, 100, "X")),
    ("环绕投票：一张把另一张包住", Vote(92, 100), Vote(94, 98)),
    ("正常换票：终点往前走，不嵌套", v, Vote(100, 101)),
    ("同一张票重复广播", v, Vote(90, 100, "X")),
    ("离线 100 个 epoch：只有一张票", v, None),
]
for name, a, b in cases:
    print("罚没" if b and is_slashable(a, b) else "安全", name)

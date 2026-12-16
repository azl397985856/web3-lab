"""把文章和笔记里引用的数字钉住。pos/ 下的代码改了、数字跟着变了，这里的断言就会红。

规则依据：github.com/ethereum/consensus-specs 的 v1.6.0（以太坊主网 2026 年 12 月的规则）。
运行：python3 -m unittest discover -s pos
"""
import contextlib
import io
import runpy
import unittest
from pathlib import Path

import estimate_stake
import inactivity
import penalties

POS = Path(__file__).resolve().parent


def load(name):
    """加载 pos/ 下的脚本。文章里的三个脚本没有 __main__ 保护，一导入就打印，所以把打印收掉"""
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(POS / name))


def run_script(name):
    """把脚本当命令行跑一遍，返回它打印的每一行"""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        runpy.run_path(str(POS / name), run_name="__main__")
    return output.getvalue().splitlines()


class FinalityTest(unittest.TestCase):
    """票超过 2/3 才确认；确认的时候，上一个被确认的才最终确定"""

    def test_everyone_online(self):
        self.assertEqual(run_script("finality.py")[1:5], [
            "epoch 100  收到 100% 的票  确认 100",
            "epoch 101  收到 100% 的票  确认 101，最终确定 100",
            "epoch 102  收到 100% 的票  确认 102，最终确定 101",
            "epoch 103  收到 100% 的票  确认 103，最终确定 102",
        ])

    def test_four_of_ten_offline(self):
        self.assertEqual(run_script("finality.py")[7:], [
            "epoch 100  收到 100% 的票  确认 100",
            "epoch 101  收到 100% 的票  确认 101，最终确定 100",
            "epoch 102  收到 60% 的票  票不够，没有确认",
            "epoch 103  收到 60% 的票  票不够，没有确认",
            "epoch 104  收到 60% 的票  票不够，没有确认",
            "epoch 105  收到 100% 的票  确认 105，最终确定 101",
        ])

    def test_exactly_two_thirds_is_not_enough(self):
        """规则是严格大于 2/3，刚好 2/3 不算"""
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            load("finality.py")["run_finality"]([2 / 3])
        self.assertIn("票不够", output.getvalue())


class SlashingTest(unittest.TestCase):
    """比的都是同一个验证者签过的两张票"""

    def setUp(self):
        script = load("slashing.py")
        self.Vote, self.is_slashable = script["Vote"], script["is_slashable"]

    def test_output(self):
        self.assertEqual(run_script("slashing.py"), [
            "罚没 双投票：终点相同，起点不同",
            "罚没 环绕投票：一张把另一张包住",
            "安全 正常换票：终点往前走，不嵌套",
            "安全 同一张票重复广播",
            "安全 离线 100 个 epoch：只有一张票",
        ])

    def test_double_vote_with_different_head(self):
        """起点和终点都一样、只有链头不同，也是双投票"""
        self.assertTrue(self.is_slashable(self.Vote(90, 100, "X"), self.Vote(90, 100, "Y")))

    def test_surround_vote_works_in_both_orders(self):
        self.assertTrue(self.is_slashable(self.Vote(92, 100), self.Vote(94, 98)))
        self.assertTrue(self.is_slashable(self.Vote(94, 98), self.Vote(92, 100)))

    def test_sharing_one_end_is_not_surround(self):
        self.assertFalse(self.is_slashable(self.Vote(92, 100), self.Vote(92, 98)))


class RewardsTest(unittest.TestCase):
    """满勤年化和质押量的平方根成反比"""

    def setUp(self):
        self.rewards = load("rewards.py")

    def test_table(self):
        self.assertEqual(run_script("rewards.py"), [
            "全网质押  1000 万 ETH：每个 epoch 20480 gwei，年化 5.26%",
            "全网质押  2000 万 ETH：每个 epoch 14481 gwei，年化 3.72%",
            "全网质押  3500 万 ETH：每个 epoch 10947 gwei，年化 2.81%",
            "全网质押  4400 万 ETH：每个 epoch  9763 gwei，年化 2.51%",
            "全网质押  7000 万 ETH：每个 epoch  7740 gwei，年化 1.99%",
            "质押量翻 4 倍，年化变成原来的 0.50 倍",
            "全网质押 4400 万 ETH：出一个块的打包奖励约 0.051 ETH，每 32 ETH 平均 0.52 年轮到一次",
        ])

    def test_inverse_of_square_root(self):
        # 质押量乘以 9，年化变成 1/3；是"平方根成反比"，不是"成反比"
        apr = self.rewards["apr"]
        self.assertAlmostEqual(apr(90_000_000) / apr(10_000_000), 1 / 3, places=3)

    def test_one_month_offline_misses_about_0_07_eth(self):
        # 2026 年 12 月，32 ETH 满勤一年的奖励，摊到每个月
        self.assertAlmostEqual(self.rewards["apr"](44_000_000) * 32 / 12, 0.067, places=3)


class InactivityTest(unittest.TestCase):
    """最终确定停摆时一直离线，罚款按离线时长的平方增长"""

    def setUp(self):
        self.xs, self.ys, self.ejected = inactivity.leak(days=28)

    def test_loss_at_7_14_21_days(self):
        for day, expected in ((7, 7.1), (14, 25.4), (21, 48.2)):
            self.assertAlmostEqual(self.ys[day * 225], expected, places=1)

    def test_loss_grows_faster_than_time(self):
        # 时间翻倍，亏的比例翻三倍多
        self.assertGreater(self.ys[14 * 225] / self.ys[7 * 225], 3)

    def test_ejected_after_about_three_weeks(self):
        self.assertAlmostEqual(self.ejected, 20.8, places=1)

    def test_matches_eth2book(self):
        # eth2book.info 的数字：4096 个 epoch 后剩约 60.7%，第 4686 个 epoch 被清退
        self.assertAlmostEqual(100 - self.ys[4096], 60.7, delta=0.5)
        self.assertAlmostEqual(self.ejected * 225, 4686, delta=2)


class PenaltiesTest(unittest.TestCase):
    """罚没（slashing）：当场扣一点，约 36 天后再按"同时有多少人被罚"扣一大笔"""

    def test_initial_penalty(self):
        self.assertAlmostEqual(penalties.initial_penalty(32), 0.0078125)

    def test_correlation_penalty(self):
        self.assertAlmostEqual(penalties.correlation_penalty(32, 0.01), 0.96)
        self.assertAlmostEqual(penalties.correlation_penalty(32, 0.10), 9.6)

    def test_one_third_slashed_takes_everything(self):
        self.assertEqual(penalties.correlation_penalty(32, 1 / 3), 32)
        self.assertEqual(penalties.correlation_penalty(32, 0.9), 32)

    def test_whistleblower_reward(self):
        reward, proposer = penalties.whistleblower_reward(32)
        self.assertAlmostEqual(reward, 0.0078125)
        self.assertAlmostEqual(proposer, reward / 8)

    def test_wait_about_36_days(self):
        days = penalties.EPOCHS_PER_SLASHINGS_VECTOR * penalties.MINUTES_PER_EPOCH / 1440
        self.assertAlmostEqual(days, 36.4, places=1)


class ConstantsTest(unittest.TestCase):
    def test_time_units(self):
        self.assertEqual(load("rewards.py")["EPOCHS_PER_YEAR"], 82125)
        self.assertEqual(inactivity.EPOCHS_PER_DAY, 225)


class EstimateStakeTest(unittest.TestCase):
    """estimate_stake.py 要联网，这里只测不用联网的部分"""

    def test_estimate_with_a_made_up_sample(self):
        gwei = 10 ** 9
        rows = [(True, 32 * gwei)] * 60 + [(False, 32 * gwei)] * 40
        validators, staked, (low, high) = estimate_stake.estimate(1000, rows)
        self.assertEqual((validators, staked), (600, 19200))
        self.assertLessEqual(low, staked)
        self.assertGreaterEqual(high, staked)

    def test_chunks(self):
        self.assertEqual([len(c) for c in estimate_stake.chunks(list(range(301)))], [150, 150, 1])


if __name__ == "__main__":
    unittest.main()

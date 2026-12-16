# web3-lab

博客里 web3 文章的配套代码，加上 WTF Academy Solidity 101 的练习合约。两块互相独立，各在自己的目录里。

## pos/

[《PoS：不挖矿了，谁来出块？》](https://lucifer.ren/blog/2026/12/16/web3-pos/) 里用到的代码，还有几段文章里没放、但数字是从它们算出来的代码。

| 文件 | 算的是什么 |
| --- | --- |
| `finality.py` | 票超过 2/3 才确认，下一次确认的时候上一个才最终确定 |
| `slashing.py` | 同一个验证者的哪两张票放在一起算可罚没 |
| `rewards.py` | 质押量和满勤年化的关系 |
| `inactivity.py` | 最终确定停摆时一直离线，余额怎么被扣 |
| `penalties.py` | 被罚没之后扣多少钱 |
| `estimate_stake.py` | 抽样估算全网有多少活跃验证者、押了多少 ETH |
| `test_pos.py` | 把上面这些数字钉住的测试 |

运行，只依赖 Python 3：

```sh
python3 pos/rewards.py                  # 其余几个同理
python3 -m unittest discover -s pos     # 全部测试
python3 pos/estimate_stake.py           # 要联网，默认抽 8 万个验证者，跑几分钟
```

`estimate_stake.py` 需要代理的话，先设好 `https_proxy` 环境变量。

规则依据 [consensus-specs v1.6.0](https://github.com/ethereum/consensus-specs/tree/v1.6.0)，对应以太坊主网 2026 年 12 月的规则。协议升级后数字会变，变了 `test_pos.py` 会红。

## solidity/

照着 [WTF Academy Solidity 101](https://github.com/WTFAcademy/WTF-Solidity) 一讲一练。合约在 `src/`，测试在 `test/`，每讲的笔记和进度在 [solidity/NOTES.md](solidity/NOTES.md)。

写合约、跑合约用 [Remix](https://remix.ethereum.org) 就够了。本地的 forge 只用来跑测试：

```sh
cd solidity
forge build
forge test
```

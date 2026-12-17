# WTF Solidity 101 练习笔记

课程是 [WTF Academy 的 Solidity 101](https://github.com/WTFAcademy/WTF-Solidity)，先做前 10 讲。

## 每一讲怎么走

1. 在 Remix 里连上本地的 `src` 目录（连法见下），在 localhost 工作区里新建文件，照着课程写合约、部署、点按钮。课程本身就是按 Remix 讲的，一个浏览器够用。
2. 在 Remix 里按保存，文件就直接进了这个仓库的 `src/`，不用另外复制。文件名跟着课程走：`WTF01_HelloWeb3.sol`、`WTF02_ValueTypes.sol`。
3. 一讲写完说一声，测试和笔记随后补上：`test/WTF01.t.sol`，加上本文里对应那一讲的三个小节。

连本地目录用的是 remixd（需要 Node.js），在仓库根目录跑：

```sh
npx @remix-project/remixd -s solidity/src
```

然后在 Remix 左侧的插件管理器里激活 Remixd，文件管理器里会多出一个 localhost 工作区。说明见 [Remixd 文档](https://remix-ide.readthedocs.io/en/latest/remixd.html)。

## 进度

| 讲 | 标题 | 状态 |
| --- | --- | --- |
| 01 | [Hello Web3](https://github.com/WTFAcademy/WTF-Solidity/tree/main/01_HelloWeb3) | 未开始 |
| 02 | [值类型](https://github.com/WTFAcademy/WTF-Solidity/tree/main/02_ValueTypes) | 未开始 |
| 03 | [函数](https://github.com/WTFAcademy/WTF-Solidity/tree/main/03_Function) | 未开始 |
| 04 | [函数输出](https://github.com/WTFAcademy/WTF-Solidity/tree/main/04_Return) | 未开始 |
| 05 | [变量数据存储和作用域](https://github.com/WTFAcademy/WTF-Solidity/tree/main/05_DataStorage) | 未开始 |
| 06 | [引用类型](https://github.com/WTFAcademy/WTF-Solidity/tree/main/06_ArrayAndStruct) | 未开始 |
| 07 | [映射类型](https://github.com/WTFAcademy/WTF-Solidity/tree/main/07_Mapping) | 未开始 |
| 08 | [变量初始值](https://github.com/WTFAcademy/WTF-Solidity/tree/main/08_InitialValue) | 未开始 |
| 09 | [常数](https://github.com/WTFAcademy/WTF-Solidity/tree/main/09_Constant) | 未开始 |
| 10 | [控制流](https://github.com/WTFAcademy/WTF-Solidity/tree/main/10_InsertionSort) | 未开始 |

## 笔记

每讲三个小节：做了什么、踩过的坑、测验里做错的题。做完一讲补一讲。

### 01 Hello Web3

- 合约：`src/WTF01_HelloWeb3.sol`
- 测试：`test/WTF01.t.sol`

做了什么：

踩过的坑：

测验里做错的题：

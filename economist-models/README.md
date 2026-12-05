# 经济学人官方开源模型（转存）

这里是《经济学人》（The Economist）在 GitHub 上以 **MIT 许可证**公开的数据和模型代码的副本，转存于 2026-12-05。每个文件夹都保留了原仓库的许可证文件（LICENCE / LICENSE），版权归 The Economist 所有。这里只有数据和代码，没有杂志文章。

| 文件夹 | 内容 | 语言 | 原仓库（转存时的版本） |
| --- | --- | --- | --- |
| [big-mac-data](big-mac-data/) | 巨无霸指数：用各国麦当劳巨无霸价格衡量汇率是否高估或低估，含原始数据和计算方法 | Python / Jupyter | [TheEconomist/big-mac-data](https://github.com/TheEconomist/big-mac-data) @ 0d97104 |
| [us-potus-model](us-potus-model/) | 2020 年美国总统大选预测模型（动态多层贝叶斯模型） | R / Stan | [TheEconomist/us-potus-model](https://github.com/TheEconomist/us-potus-model) @ b89e602 |
| [2022-france-election-model](2022-france-election-model/) | 2022 年法国总统大选预测模型 | R | [TheEconomist/2022-france-election-model](https://github.com/TheEconomist/2022-france-election-model) @ f5b7297 |
| [2021-germany-election-model-PUBLIC](2021-germany-election-model-PUBLIC/) | 2021 年德国联邦议院选举预测模型 | R | [TheEconomist/2021-germany-election-model-PUBLIC](https://github.com/TheEconomist/2021-germany-election-model-PUBLIC) @ 89bf9b4 |

## 没有转存的

- **太大，GitHub 放不下**（单个文件超过 100MB，整个仓库好几个 G），请直接看原仓库：
  - 新冠全球超额死亡模型（约 9.8 GB）：https://github.com/TheEconomist/covid-19-the-economist-global-excess-deaths-model
  - 乌克兰战火模型（约 7 GB）：https://github.com/TheEconomist/the-economist-war-fire-model
- **没有开源许可证**的仓库（比如新冠超额死亡追踪器、GDP 每小时产出估算）：没有许可证就不能转载，只能在原仓库阅读。
- 经济学人全部公开仓库：https://github.com/TheEconomist

## 学英语怎么用

每个模型的 README 都是经济学人数据团队写的英文说明，篇幅短、用词专业，适合精读：先读 [big-mac-data/README.md](big-mac-data/README.md)，再读选举模型的说明。遇到看不懂的句子可以发给 Claude 讲解。

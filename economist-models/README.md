# 经济学人官方开源模型（转存）

这里是《经济学人》（The Economist）在 GitHub 上以 **MIT 许可证**公开的数据和模型代码的副本，转存于 2026-12-05，共 18 个仓库。每个文件夹都保留了原仓库的许可证文件（LICENCE / LICENSE），版权归 The Economist 所有。这里只有数据和代码，没有杂志文章。

| 文件夹 | 内容 | 语言 | 原仓库（转存时的版本） |
| --- | --- | --- | --- |
| [big-mac-data](big-mac-data/) | 巨无霸指数：用各国麦当劳巨无霸价格衡量汇率是否高估或低估，含原始数据和计算方法 | Python / Jupyter | [TheEconomist/big-mac-data](https://github.com/TheEconomist/big-mac-data) @ 0d97104 |
| [us-potus-model](us-potus-model/) | 2020 年美国总统大选预测模型（动态多层贝叶斯模型） | R / Stan | [TheEconomist/us-potus-model](https://github.com/TheEconomist/us-potus-model) @ b89e602 |
| [2022-france-election-model](2022-france-election-model/) | 2022 年法国总统大选预测模型 | R | [TheEconomist/2022-france-election-model](https://github.com/TheEconomist/2022-france-election-model) @ f5b7297 |
| [2021-germany-election-model-PUBLIC](2021-germany-election-model-PUBLIC/) | 2021 年德国联邦议院选举预测模型 | R | [TheEconomist/2021-germany-election-model-PUBLIC](https://github.com/TheEconomist/2021-germany-election-model-PUBLIC) @ 89bf9b4 |
| [graphic-detail-data](graphic-detail-data/) | “图表细节”（Graphic Detail）栏目背后的数据和代码 | | [TheEconomist/graphic-detail-data](https://github.com/TheEconomist/graphic-detail-data) @ af50af9 |
| [oecd_regional_inequality](oecd_regional_inequality/) | OECD 国家地区不平等数据与分析 | | [TheEconomist/oecd_regional_inequality](https://github.com/TheEconomist/oecd_regional_inequality) @ 56d3641 |
| [normalcy-index-data](normalcy-index-data/) | 疫情后“恢复正常指数”数据 | | [TheEconomist/normalcy-index-data](https://github.com/TheEconomist/normalcy-index-data) @ d3d8fc6 |
| [fed_betting_markets](fed_betting_markets/) | 美联储主席去留的博彩市场追踪 | | [TheEconomist/fed_betting_markets](https://github.com/TheEconomist/fed_betting_markets) @ c78671a |
| [covid-19-risk-estimator](covid-19-risk-estimator/) | 新冠个人风险估算器的诊断编码与复现代码 | | [TheEconomist/covid-19-risk-estimator](https://github.com/TheEconomist/covid-19-risk-estimator) @ 2a45840 |
| [covid-19-age-adjusted-ifr](covid-19-age-adjusted-ifr/) | 按人口年龄结构调整的新冠病死率 | | [TheEconomist/covid-19-age-adjusted-ifr](https://github.com/TheEconomist/covid-19-age-adjusted-ifr) @ 796d790 |
| [covid-19-us-seroprevalence-model](covid-19-us-seroprevalence-model/) | 美国新冠血清阳性率模型 | | [TheEconomist/covid-19-us-seroprevalence-model](https://github.com/TheEconomist/covid-19-us-seroprevalence-model) @ c1bce6b |
| [covid-19-uk-seroprevalence-model](covid-19-uk-seroprevalence-model/) | 英国新冠血清阳性率模型 | | [TheEconomist/covid-19-uk-seroprevalence-model](https://github.com/TheEconomist/covid-19-uk-seroprevalence-model) @ fa33fe8 |
| [covid-19-italy-herd-immunity-GD](covid-19-italy-herd-immunity-GD/) | 意大利群体免疫分析（缺 `source-data/italy-excess-deaths/italy_total_source_2020_06_30.csv`：原仓库用 Git LFS 存放，约 229MB，超过 GitHub 单文件上限，没有转存） | | [TheEconomist/covid-19-italy-herd-immunity-GD](https://github.com/TheEconomist/covid-19-italy-herd-immunity-GD) @ a4aacc3 |
| [covid-19-wuhan-excess-deaths](covid-19-wuhan-excess-deaths/) | 武汉超额死亡估算 | | [TheEconomist/covid-19-wuhan-excess-deaths](https://github.com/TheEconomist/covid-19-wuhan-excess-deaths) @ 306f705 |
| [covid-19-after-a-stumbling-start-the-eu-is-vaccinating-at-a-fast-pace](covid-19-after-a-stumbling-start-the-eu-is-vaccinating-at-a-fast-pace/) | 欧盟疫苗接种进度分析 | | [TheEconomist/covid-19-after-a-stumbling-start-the-eu-is-vaccinating-at-a-fast-pace](https://github.com/TheEconomist/covid-19-after-a-stumbling-start-the-eu-is-vaccinating-at-a-fast-pace) @ db2e92a |
| [the-economist-ukraine-war-dead-and-wounded-estimates](the-economist-ukraine-war-dead-and-wounded-estimates/) | 乌克兰战争伤亡估算（2022 年起） | | [TheEconomist/the-economist-ukraine-war-dead-and-wounded-estimates](https://github.com/TheEconomist/the-economist-ukraine-war-dead-and-wounded-estimates) @ e396a7f |
| [Grim-Tallies](Grim-Tallies/) | 冲突死亡统计（“Grim Tallies”专题）的复现数据和代码 | | [TheEconomist/Grim-Tallies](https://github.com/TheEconomist/Grim-Tallies) @ 39ef9d9 |
| [cultural_map_python](cultural_map_python/) | 世界价值观调查“文化地图”的 Python 实现 | | [TheEconomist/cultural_map_python](https://github.com/TheEconomist/cultural_map_python) @ 2cea563 |

## 没有转存的

- **太大，GitHub 放不下**（单个文件超过 100MB，整个仓库好几个 G），请直接看原仓库：
  - 新冠全球超额死亡模型（约 9.8 GB）：https://github.com/TheEconomist/covid-19-the-economist-global-excess-deaths-model
  - 乌克兰战火模型（约 7 GB）：https://github.com/TheEconomist/the-economist-war-fire-model
- **没有开源许可证**的仓库（比如新冠超额死亡追踪器、GDP 每小时产出估算）：没有许可证就不能转载，只能在原仓库阅读。
- 经济学人全部公开仓库：https://github.com/TheEconomist

## 学英语怎么用

每个模型的 README 都是经济学人数据团队写的英文说明，篇幅短、用词专业，适合精读：先读 [big-mac-data/README.md](big-mac-data/README.md)，再读选举模型的说明。遇到看不懂的句子可以发给 Claude 讲解。

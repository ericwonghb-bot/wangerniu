# China crowdfunding trending leaderboard

Nov 16, 2026 · @Eric

Scope as confirmed: China only, all reward categories, no specific project type. Window: live on 16 Nov 2026 or ended on/after 17 Oct 2026. All amounts in RMB (¥).

## 1. Executive summary

- **One campaign is the market.** 《艾希：续》(ICEY sequel, Steam game) closed on 15 Nov at ¥42.36M from 257,990 backers, about 85% of all money in the top 25 (the other 24 total about ¥7.47M). It is also roughly double the largest previously completed project on Modian's all-time list (¥20.2M).
- **Tabletop and cards are the dependable middle.** 9 of the top 25 are tabletop games and 6 are tarot/collectible cards. Outside ICEY, tabletop holds 3 of the top 7.
- **Tech hardware is thin and binary.** Two tech projects did well (a portable mahjong machine at ¥1.35M, an AI music keyboard at ¥261k); 7 of the 11 live tech listings were under 25% funded.
- **Film, music and home categories had zero live projects** on Modian at access time. There is no direct comparable for a film or short-drama campaign.
- **High goals fail, low goals clear.** 23 of the top 25 set goals of ¥50,000 or less. The two visible big-goal campaigns (¥1,000,000 and ¥320,000) stalled at 24–36%.

## 2. Methodology

**Platforms**

| Platform | Result |
| --- | --- |
| 摩点 Modian (zhongchou.modian.com) | Accessed. Public listing and project pages. Sole data source for the rankings. |
| 京东众筹 JD Crowdfunding | Not included. The fetch was blocked in this session, and The Paper reported that JD suspended the business on 10 Oct 2022 (thepaper.cn/newsDetail\_forward\_20239061). |
| 淘宝众筹 / 造点新货 | Not accessed. No public listing page was reachable and I found no current status report. Status unknown. |
| Kickstarter / Indiegogo China-based creators | Not scanned (out of the confirmed scope). |

**Access time.** All Modian pages were retrieved on 2026-11-16, roughly 14:25–14:50 UTC (22:25–22:50 Beijing). Per-figure timestamps to the minute were not logged. Pages were served from caches of different ages: the same project showed different totals on different pages. Where captures disagree, the table uses the highest figure seen.

**Scoring.** 7-day momentum is not published by Modian, so it is marked n/a and its 20% was redistributed pro rata:

| Metric | Suggested | Used |
| --- | --- | --- |
| Funds raised | 30% | 37.5% |
| Backers | 25% | 31.25% |
| % of goal | 15% | 18.75% |
| 7-day momentum | 20% | n/a |
| Engagement | 10% | 12.5% (creator update count only; comment counts did not render) |

Each metric is log10-scaled and min-max normalised to 0–1 across the 25 eligible projects, then weighted and multiplied by 100. Deviation from the brief: normalisation is across the whole set, not within category, because most categories have only 1–6 verified projects.

**Currency.** All figures are RMB as shown on page. No conversion applied.

**Eligibility.** A project is in the leaderboard only if its deadline or success date was read from its own project page and falls in the window. "Verified" below means read from a Modian page; anything else is labelled.

## 3. Overall leaderboard — top 25

Country: Modian pages do not show creator location; all are listed as CN (platform), creator location n/a. "Capture Δ" is the change between two cached captures of the same project; the interval is unknown, so it is an estimate of direction, not a 7-day figure.

| Rank | Project | Platform | Category | Country | Raised | Goal | % funded | Backers | Avg. pledge | 7-day momentum | Days left | Why it stands out | URL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 《艾希：续》ICEY sequel, Steam | Modian | Games | CN | ¥42,356,901 | ¥10,000 | 423,569% | 257,990 | ¥164 | n/a; capture Δ +¥1.03M, +4,082 backers in the closing days | Ended 15 Nov | Sequel to a known indie game. The ¥598 top tier alone had 36,643 backers (about ¥21.9M, over half the total). Score 95.5. | https://zhongchou.modian.com/item/160465.html |
| 2 | 《永夜光墟》SHEOL board game | Modian | Tabletop | CN | ¥1,017,328 | ¥10,000 | 10,173% | 490 | ¥2,076 | n/a; capture Δ +¥74,356, +23 | 28 | Highest average pledge in the set; limited ¥2,488–2,498 deluxe tiers sold out; 17 updates. Score 48.1. | https://zhongchou.modian.com/item/160061.html |
| 3 | 奕时光 portable automatic mahjong machine | Modian | Tech | CN | ¥1,353,096 | ¥150,000 | 902% | 803 | ¥1,685 | n/a | Ended 21 Oct | Only hardware above ¥1M. One product at ¥1,599–1,699, released in capped batches (50, 150, 200) that each sold out; 20 updates. Score 46.2. | https://zhongchou.modian.com/item/159713.html |
| 4 | 目标占领地球 特六 BJD doll blind box | Modian | Toys | CN | ¥2,210,851 | ¥50,000 | 4,422% | 1,551 | ¥1,425 | n/a; capture Δ +¥1.16M, +585 | 12 | Largest live campaign. ¥658 all-in set (2,399 units) and ¥149 add-on (3,189 units) carry it; no video, 1 update. Score 45.3. | https://zhongchou.modian.com/item/160454.html |
| 5 | 飞龙秘境 dragon-themed board game | Modian | Tabletop | CN | ¥321,476 | ¥3,000 | 10,716% | 773 | ¥416 | n/a | Ended 1 Nov | Broadest tabletop backer base; ¥428 all-in tier took 453 backers; deadline extended at least once. Score 42.1. | https://zhongchou.modian.com/item/158999.html |
| 6 | AuraFlow Tap AI music keyboard | Modian | Tech | CN | ¥261,045 | ¥10,000 | 2,610% | 557 | ¥469 | n/a | Ended 22 Oct | 500 of 557 backers came through two capped early-bird tiers (¥449 ×200, ¥469 ×300), both sold out. Score 36.8. | https://zhongchou.modian.com/item/159976.html |
| 7 | 星战前夜：新伊甸之战 EVE board game | Modian | Tabletop | CN | ¥400,182 | ¥10,000 | 4,002% | 200 | ¥2,001 | n/a; capture Δ +¥96,232, +54 | Ended 6 Nov | Licensed IP; 180 of 200 backers chose ¥1,360 or ¥2,888 tiers. Score 36.1. | https://zhongchou.modian.com/item/160372.html |
| 8 | 1987永远的红楼梦 signed collector set | Modian | Publishing | CN | ¥306,978 | ¥50,000 | 614% | 660 | ¥465 | n/a | 13 | TV-series nostalgia with actor signatures; ¥768 all-in signed tier has 282 backers. Score 31.2. | https://zhongchou.modian.com/item/160431.html |
| 9 | 【旧影鎏光】民国塔罗 tarot deck | Modian | Cards | CN | ¥117,504 | ¥40,000 | 294% | 450 | ¥261 | n/a; capture Δ +¥26,598, +97 across three captures | 6 | Still adding backers late; 18 updates, the most of any card project. Score 28.6. | https://zhongchou.modian.com/item/159841.html |
| 10 | 夜陨 dark-fantasy TRPG (5E rules) | Modian | Tabletop | CN | ¥115,145 | ¥1,000 | 11,515% | 109 | ¥1,056 | n/a | 24 | Small base, high spend: 93 backers on ¥898 and ¥1,296 early-bird all-in tiers. % funded is inflated by a ¥1,000 goal. Score 26.5. | https://zhongchou.modian.com/item/161038.html |
| 11 | 散文诗 tarot, daily edition | Modian | Cards | CN | ¥84,700 | ¥35,000 | 242% | 867 | ¥98 | n/a | Ended 18 Oct | Volume play: 677 backers on one ¥88 early-bird tier. Score 25.9. | https://zhongchou.modian.com/item/160339.html |
| 12 | 【白夜雷诺曼】watercolour Lenormand deck | Modian | Cards | CN | ¥97,358 | ¥20,000 | 487% | 485 | ¥201 | n/a | Ended 13 Nov | Three capped early-bird tiers (¥116–256) took 367 backers. Score 25.1. | https://zhongchou.modian.com/item/160708.html |
| 13 | 梦境法则 card battle game | Modian | Tabletop | CN | ¥105,273 | ¥10,000 | 1,053% | 326 | ¥323 | n/a; capture Δ +¥42,560, +130 | 7 | Fastest relative growth between captures (+68%); ¥269 early bird sold out at 100. Score 24.4. | https://zhongchou.modian.com/item/161300.html |
| 14 | 《阴霾之下的基尔福斯》board game | Modian | Tabletop | CN | ¥94,205 | ¥10,000 | 942% | 171 | ¥551 | n/a | Deadline 25 Oct (final label not shown) | 139 backers on a ¥376 early-bird core tier; 9 updates. Score 24.0. | https://zhongchou.modian.com/item/159921.html |
| 15 | 帝国挽歌 card-driven historical wargame | Modian | Tabletop | CN | ¥147,772 | ¥20,000 | 739% | 252 | ¥586 | n/a | 46 | Long runway and already 7x goal; ¥578 early bird sold out at 158. Score 23.4. | https://zhongchou.modian.com/item/161292.html |
| 16 | 《隐梦交织》Victorian mystery game | Modian | Games | CN | ¥58,227 | ¥10,000 | 582% | 552 | ¥105 | n/a | 6 | Second-largest video-game backer count after ICEY; 369 backers at ¥38. Score 22.0. | https://zhongchou.modian.com/item/160322.html |
| 17 | 《四渡赤水》wargame | Modian | Tabletop | CN | ¥79,109 | ¥10,000 | 791% | 483 | ¥164 | n/a | Ended 25 Oct | Two 200-unit early-bird tiers (¥148, ¥158) both sold out. Score 21.7. | https://zhongchou.modian.com/item/160256.html |
| 18 | 天命山海 collectible cards, final set | Modian | Cards | CN | ¥87,106 | ¥20,000 | 436% | 207 | ¥421 | n/a; capture Δ +¥21,921, +52 | 11 | Series finale; 159 backers on the ¥368 all-in tier. Score 21.6. | https://zhongchou.modian.com/item/160076.html |
| 19 | 《深渊行纪》hand-drawn 1–2 player board game | Modian | Tabletop | CN | ¥76,878 | ¥15,000 | 513% | 270 | ¥285 | n/a; capture Δ +¥9,511, +36 | 18 | 198 of 199 early-bird ¥278 slots taken. Score 21.2. | https://zhongchou.modian.com/item/160786.html |
| 20 | 《家》hand-coloured film picture book | Modian | Publishing | CN | ¥85,453 | ¥30,000 | 285% | 340 | ¥251 | n/a; capture Δ +¥7,015, +27 | 3 | Film-derived print product; ¥158 early bird sold out at 320. Score 21.2. | https://zhongchou.modian.com/item/160761.html |
| 21 | 《一听就懂的黄帝内经》uncut-edge book | Modian | Publishing | CN | ¥111,414 | ¥30,000 | 371% | 908 | ¥123 | n/a; capture Δ +¥69,418, +569 | 9 | Most backers outside ICEY and BJD at a ¥99–119 price; zero updates. Score 19.5. | https://zhongchou.modian.com/item/160748.html |
| 22 | NAMI 十二生肖·羊 zodiac coin and cards | Modian | Design | CN | ¥83,593 | ¥12,000 | 697% | 256 | ¥327 | n/a | Ended 15 Nov | Only design project in the set; ¥198 coin sold out at 200. Score 17.6. | https://zhongchou.modian.com/item/161326.html |
| 23 | 苍生怒 Water Margin collectible cards | Modian | Cards | CN | ¥135,552 | ¥80,000 | 169% | 105 | ¥1,291 | n/a | Ended 16 Nov | Few backers, high spend: ¥1,640 tier sold out at 39. Score 16.2. | https://zhongchou.modian.com/item/161341.html |
| 24 | 《无法同意的用户协议》meta puzzle game | Modian | Games | CN | ¥24,524 | ¥10,000 | 245% | 709 | ¥35 | n/a; capture Δ +¥6,851, +200 | 21 | Lowest price, wide reach: 709 backers at mostly ¥18–20. Score 14.4. | https://zhongchou.modian.com/item/161183.html |
| 25 | 权迎升三国五虎 commemorative cards | Modian | Cards | CN | ¥95,036 | ¥12,345 | 770% | 64 | ¥1,485 | n/a | Under 1 | 64 backers bought 258 of 268 ¥318 all-in sets (up to 10 each). Score 10.4. | https://zhongchou.modian.com/item/161454.html |

## 4. Category leaderboards

Ranked by the same score. Entries marked \* are from listing pages only: amounts are verified, but the deadline was not checked, so window eligibility is unconfirmed. Fewer than five rows means fewer than five were found.

**Tabletop (40 live listings)**

| # | Project | Raised | Backers |
| --- | --- | --- | --- |
| 1 | 永夜光墟 | ¥1,017,328 | 490 |
| 2 | 飞龙秘境 | ¥321,476 | 773 |
| 3 | 星战前夜：新伊甸之战 | ¥400,182 | 200 |
| 4 | 夜陨 | ¥115,145 | 109 |
| 5 | 梦境法则 | ¥105,273 | 326 |

**Cards (22 live listings)**

| # | Project | Raised | Backers |
| --- | --- | --- | --- |
| 1 | 民国塔罗 | ¥117,504 | 450 |
| 2 | 散文诗塔罗 | ¥84,700 | 867 |
| 3 | 白夜雷诺曼 | ¥97,358 | 485 |
| 4 | 天命山海 | ¥87,106 | 207 |
| 5 | 苍生怒 | ¥135,552 | 105 |

**Video games (39 live listings)**

| # | Project | Raised | Backers |
| --- | --- | --- | --- |
| 1 | 艾希：续 | ¥42,356,901 | 257,990 |
| 2 | 隐梦交织 | ¥58,227 | 552 |
| 3 | 无法同意的用户协议 | ¥24,524 | 709 |
| 4\* | 《蛹月》bishoujo game | ¥45,533 | 295 |
| 5\* | 《致名为爱丽丝的你》RPG | ¥45,178 | 269 |

**Publishing (18 live listings)**

| # | Project | Raised | Backers |
| --- | --- | --- | --- |
| 1 | 1987永远的红楼梦 | ¥306,978 | 660 |
| 2 | 《家》连环画 | ¥85,453 | 340 |
| 3 | 一听就懂的黄帝内经 | ¥111,414 | 908 |
| 4\* | 《了不起的盖茨比》limited edition | ¥47,658 | 90 |
| 5\* | 俾斯麦/沙恩霍斯特 3D cutaway book | ¥44,623 | 118 |

**Tech (11 live listings)**

| # | Project | Raised | Backers |
| --- | --- | --- | --- |
| 1 | 奕时光 mahjong machine | ¥1,353,096 | 803 |
| 2 | AuraFlow Tap | ¥261,045 | 557 |
| 3\* | 果壳宇宙 tarot handheld | ¥33,366 | 180 |
| 4\* | 指映触控板 touchpad | ¥13,700 | 90 |

**Toys and models (21 live listings)**

| # | Project | Raised | Backers |
| --- | --- | --- | --- |
| 1 | 特六 BJD blind box | ¥2,210,851 | 1,551 |

The next two by money both missed their goals (see section 7). Everything after them was under ¥25,000.

**Design (96 live listings):** NAMI 十二生肖·羊 (¥83,593, 256 backers). The top live design listing was only ¥30,687\*, so this is the most crowded and lowest-yield category.

**Other:** 文玩 (curios) 31 live, top ¥13,086\*. 动漫 (comics) 2 live. 影视 (film), 音乐 (music) and 家居 (home) each showed 0 live projects.

## 5. Rising stars

Modian pages do not show launch dates, so "launched within 14 days" cannot be verified. These are **estimates** based on high item IDs (newer listings) and few updates. Pledge velocity is unknown except where two captures exist.

| Project | Category | Raised | Backers | Signal |
| --- | --- | --- | --- | --- |
| 梦境法则 | Tabletop | ¥105,273 | 326 | +¥42,560 and +130 backers between captures |
| 帝国挽歌 | Tabletop | ¥147,772 | 252 | 739% of goal with 46 days left; first early bird sold out |
| 无法同意的用户协议 | Games | ¥24,524 | 709 | Backers 509 to 709 between captures |
| 夜陨 | Tabletop | ¥115,145 | 109 | ¥1,056 average pledge; early-bird tiers closed |
| 《重生2我独自逆袭》live-action interactive game\* | Games | ¥39,561 | 195 | Newest item ID seen (161508); 791% of goal. Deadline not checked. |

## 6. Ending soon (under 7 days, still adding)

| Project | Deadline (Beijing) | Raised | Evidence of late growth |
| --- | --- | --- | --- |
| 权迎升三国五虎 | 17 Nov 19:01 | ¥95,036 | None captured; 258 of 268 all-in sets gone |
| 《家》连环画 | 19 Nov 23:59 | ¥85,453 | +¥7,015, +27 backers between captures |
| 隐梦交织 | 23 Nov 12:00 | ¥58,227 | Update posted 11 Nov; no second capture |
| 民国塔罗 | 23 Nov 14:00 | ¥117,504 | ¥90,906 to ¥100,114 to ¥117,504 across three captures |

## 7. Pattern analysis

- **Money follows existing audiences.** The top of the table is a game sequel (ICEY), licensed IP (EVE Online board game), a 1987 TV series (红楼梦) and series continuations (天命山海 "final set"). Original, unknown-brand projects cluster below ¥150,000.
- **Sub-genres drawing money:** big-box and campaign board games (average pledge ¥416–2,076), tarot and Lenormand decks (¥98–261), Chinese-classics collectible cards (Water Margin, Three Kingdoms; ¥1,291–1,485 from very few buyers), and collector-edition books.
- **Two price bands recur.** A volume tier under about ¥130 (game keys ¥18–46, tarot ¥78–136, books ¥99–168) and an "ALLIN" bundle from ¥368 to ¥2,888 that carries the revenue. Nearly every top campaign labels its top tier ALLIN. In ICEY the ¥45.6 digital tier had 133,297 backers in an earlier capture, but the ¥598 tier produced over half the money.
- **Capped early birds with small discounts.** Discounts are typically ¥10–100 (¥449 vs ¥499; ¥1,599 vs ¥1,699; ¥578 then ¥588 then ¥598), limited to 50–320 units, and they sell out. Creators then open "追加" (additional) batches rather than one unlimited tier.
- **Goals are set to be cleared.** 23 of 25 goals are ¥50,000 or less and 9 are exactly ¥10,000. Percent funded therefore says little; 夜陨 shows 11,515% on a ¥1,000 goal with 109 backers.
- **Video helps but is not required.** 11 of 24 checked top projects had a video, 13 did not. Tabletop uses it most (6 of 9); cards least (1 of 6). The ¥2.2M BJD campaign had none.
- **Update cadence tracks rank.** Excluding ICEY and BJD, the top seven have 10–20 creator updates (mahjong 20, 永夜光墟 17, EVE 11, AuraFlow 11, 飞龙秘境 10). Mid-table projects have 0–7. Updates often announce unlocked extras and deadline extensions (飞龙秘境, BJD and others extended).
- **Early surge.** A Zhihu write-up (secondary source, not verified on platform) says ICEY passed ¥1M with 6,651 backers in its first ten minutes on 1 Oct, with 26,100 pre-launch followers. Captures also show it still adding about ¥1.03M in its final days. Modian's pre-launch (预热) pages publicly show follower counts before launch.
- **Platform and geography.** Modian is the only accessible Chinese reward platform in this scan, and it is a hobby-collector audience: games, tabletop, cards, toys, books. One project page states no shipping to Hong Kong, Macau, Taiwan or overseas, which suggests a mainland-only buyer base.
- **Counter-examples.** 精灵王座——白金誓言 (film-studio figure): ¥1,000,000 goal, ¥241,894–260,447 raised (24–26%) at its 24 Oct deadline, effectively one ¥952 product; the same creator's companion campaign was cancelled on 9 Nov. 梵高「麦田与柏树」brick art: ¥320,000 goal, 33–36% at its 29 Oct deadline, a single ¥988 tier and one update. Both combined a high all-or-nothing goal with a single high-priced item. In tech, 7 of 11 live listings were below 25% funded, three of them at ¥0.

## 8. Implications for a new campaign

1. **Set the public goal at the true production minimum, ideally ¥50,000 or less.** Test: if your minimum is above ¥100,000, treat that as a risk flag; both visible failures had goals of ¥320,000 or more.
2. **Build two anchors: an entry tier under ¥130 and an all-in bundle at 3–6x that price.** Test: the all-in tier should deliver at least half of revenue by day 7; if not, the bundle is under-specified.
3. **Cap the early bird at 100–300 units with a ¥10–100 discount, then release an "additional" batch.** Test: the first batch should sell out within 48 hours; if it does not, the pre-launch audience was too small to launch.
4. **Run a pre-launch page and track followers before launch.** Test: record follower count at launch and backers at 24 hours to get your own conversion rate; do not launch until followers exceed your early-bird cap several times over.
5. **Plan at least ten creator updates, tied to unlocks.** Test: compare daily pledges on update days against non-update days.

For a film or short-drama project specifically: Modian had no live film projects. The nearest evidence is film- and TV-derived physical products (红楼梦 collector set, 《家》picture book) and live-action interactive games (《重生2我独自逆袭》, ¥39,561 from 195 backers). Packaging the project as a collectible or an interactive title has precedent here; funding production of the drama itself does not, on this data.

## 9. Data limitations

- **Single platform.** JD Crowdfunding is closed and Taobao's programme was not reachable, so this is a Modian ranking, not a China-wide one. Mass-market consumer hardware, which historically sat on JD and Taobao, is under-represented.
- **Cached pages.** Figures come from caches of unknown and differing age. Live totals are likely higher than shown. ICEY's final total may exceed ¥42,356,901; that figure was captured with two days still on the clock.
- **No true 7-day momentum.** Not published. Capture deltas are directional only.
- **Engagement is a proxy.** Comment counts rendered as 0 on every page and follower counts did not render; only creator update counts were usable.
- **Recently ended campaigns are under-sampled.** Modian has no sort by end date, listing pages returned 12 items each, and deeper pages were blocked. Large campaigns that ended between 17 Oct and 16 Nov and never appeared in a cached "live" list may be missing.
- **Launch dates and creator location are not shown.** Rising-star selection and the Country column are therefore weak.
- **Normalisation was global, not per category,** which favours categories with high ticket prices.
- **Out-of-window projects excluded but seen in caches:** 匕首心 (¥1,611,603, ended 7 Oct), 桑托里尼 (¥1,618,138, ended 1 Sep), 蚀教追猎 (¥853,855, ended 10 Sep), 屋仙 (¥707,682, ended 14 Sep). All four are tabletop, which supports the category finding as historical context only.

## Sources

- Modian listings: https://zhongchou.modian.com/all/top\_money/going and the category equivalents (games, tablegames, toys, cards, publishing, technology, film-video, music, design, comics, home, curio); https://zhongchou.modian.com/all/top\_money/success; https://zhongchou.modian.com/all/top\_time/end
- Modian project pages: URLs in the leaderboard table
- JD closure: https://www.thepaper.cn/newsDetail\_forward\_20239061
- ICEY launch-night figures (secondary): https://zhuanlan.zhihu.com/p/2089452146261603966

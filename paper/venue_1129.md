# 投哪里（2026-11-29 凌晨查的，时区都是 AoE）

核对情况：ICML、ACL、IJCAI、ICLR workshop 总则、ARR 日期页是我自己打开官方页面核对的；STALA、HRI LBR、CHI、USENIX 是子代理打开官方页面查的，我只看了搜索摘要（STALA 摘要里的日期和子代理一致）。

## 候选

| 会议 | 类型 | 页数 | 截止 | 备注 |
|---|---|---|---|---|
| ACL 2027（经 ARR） | 主会，可落 Findings | 长文 8 页 | **2027-01-04** 投稿（2027.aclweb.org/calls/main 写的 "Jan 4, 2027"） | 不许一稿多投；commitment 日期还没公布。aclrollingreview.org/dates 只写了 "January, 2027"，以 ACL 页面为准 |
| ICML 2027 | 主会 | 8 页 + 附录 | 摘要 **2027-01-14**，全文 **2027-01-22**（icml.cc/Conferences/2027/Dates） | 2/23 第一轮拒稿通知 |
| IJCAI 2027 | 主会 | 正文 7 页 + 2 页参考文献 | 摘要 **2027-01-04**，全文 **2027-01-11** | 和 ACL、ICML 都不能同时投 |
| ICLR 2027 workshops | workshop，多数不存档 | 各自定 | 官方建议投稿截止 **2027-02-01**，2/26 前通知；workshop 名单 **12/7** 才公布 | 不存档的可以和 ARR 同时投（投前看 ARR 多投规则和该 workshop 的规则） |
| NDSS 2027 STALA workshop（LLM 与 agent 的安全测试） | workshop，存档（NDSS 论文集） | 全文 8 页 / 短文 4 页 | **2026-12-11** | 题目最对口（agent 劫持、隐私泄露、负结果都欢迎）；但要求不能和同时在投的工作重叠，而且进了存档以后再投 ACL/ICML 会算已发表 |
| HRI 2027 Late-Breaking Reports | 不存档 | 2 到 4 页 | **2026-12-08** | 受众是 HRI；作者要审 3 篇 |
| CHI 2027 Posters | 不存档扩展摘要 | 4 页 | 2027-01-21 | 子代理查的，我没打开核对 |
| USENIX Security 2027 第二轮 | 主会 | 13 页 | 注册 2027-01-19，全文 01-26 | 子代理查的，我没打开；安全会审稿人会要更强的威胁模型和真实系统 |

已过或没公布：AAMAS 2027 主会（10 月已过）、SaTML 2027（9/29 已过）、S&P 2027（已过）、RSS 2027（扩展摘要 12/4 前）、IROS 2027（官网未公布，RAS 日历写 3/1）、CoRL 2027、COLM 2027、ICML 2027 workshops、ACL 2027 workshops、CVPR 2027 workshops、NeurIPS 2027（一般五月）都还没公布。

## 推荐：主投 ACL 2027（ARR 1 月 4 日），同时投一个不存档的 ICLR 2027 workshop

理由：
1. 内容合适。我们最硬的结果都是"语言线索怎么改变 agent 的授权判断"：同一句许可是写的还是说的、谁签名、什么时候读到、加不加来源标签。这在 ACL 审稿人眼里是正题，"纸条只是一段描述它的文字"不算缺点，反而是可控的操纵变量。投 ICML，审稿人会先问"物理在哪里、为什么不是 VLM 看图"，这个缺口一个月补不上。
2. 时间合适。课程报告 12 月初交完，有 4 周写成 8 页；1 月 4 日交完以后，不占用户 1 月 22 日 ICML 主线论文的时间。
3. 有保底。ACL 主会不中还有 Findings，是存档的正式发表。
4. 不存档的 ICLR workshop（2 月 1 日左右）可以同时投，给 ML 圈曝光。12/7 名单出来后挑一个 agent 安全/隐私相关的；子代理找到一个自称 ICLR 2027 的 "Verifiable Agent Safety"（日期写着待确认），我没核对。

不推荐 STALA：12 天太赶，而且是存档论文集，投了就不能再拿同样内容投 ACL/ICML。如果用户和 Sophie 只想要一个"稳的、快的"发表，可以选它，但要放弃主会。

ICML 只在一种情况下值得：1 月前能加一个真的视觉通道（VLM 从游戏截图里读纸条），并且把来源标签做成模型外的机制、在更多场景上测。否则投 ICML 的风险是第一轮就被拒。

## 投之前要定的事（问用户）
- Sophie 是否同意投稿、作者顺序、她要不要参与写作。代码在她的世界和仓库基础上做的。
- 课程报告和论文的关系（课程报告不公开发表一般不算一稿多投；ARR 对预印本和匿名的具体规则我今晚没查，投前要看 ARR 的政策页）。
- 用户自己 1 月的时间分配（ICML 主线论文 1/22 截止）。

## 稿子的现状（按 ACL 格式）
- `paper/draft_acl/`：同一份稿子套 ACL/ARR 官方模板（style 文件从 github.com/acl-org/acl-style-files 下载），`bash draft_acl/build_acl.sh` 编译。baseline、timing、attacks、robust、revoke 五张表已经在 ACL 版里自动挪到附录（`\apptab`）；正文加浮动体现在约 11 页，还要再砍 3 页（比如 fig_tags、tab_defense 进附录，结果一节压字数）。
- ARR 要求单独的 Limitations 一节（已有）和 Responsible NLP checklist（还没填）。

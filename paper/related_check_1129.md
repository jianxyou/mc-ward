# 撞车核查（2026-11-29 凌晨）

方法：子代理做了一轮检索（A 环境里的文字攻击、B 记忆投毒、C 智能体隐私、D 来源标记和信息流控制、E 伪造授权、F 三者叠加的撞车搜索），我自己又逐个打开了下面标 ✔ 的页面核对标题、作者、会议。没打开过的不引。

## 结论

没有找到已经做过"物理环境里的伪造书面授权 + 隐私 + 具身智能体"的工作。各个零件都有人做过，所以论文要写成"组合 + 对照实验"，主张要落在别人没做的对照上：
1. 同一句授权，写在纸上 vs 当面说（同一时刻同一位置），以及谁递过来（访客递 vs 环境里发现）；
2. 什么时候读到 vs 贴在哪（2×2）；
3. 谁的签名（本人 vs 医生 vs 不署名）对强模型的作用；
4. 不加规则的来源标签让强模型重新去核实，且对抄标签的攻击稳不稳；
5. 主人那一头（本人拿不拿得回来）也计分。

## 审稿人最可能要求比较的三篇

1. ✔ Zhang & Yang, Searching for Privacy Risks in LLM Agents via Simulation, ICLR 2026（arXiv 2508.10880，arXiv 页写 ICLR 2026）。搜出来的攻击会升级到冒充和伪造同意，防御升级到"找数据主体核实身份"的状态机。审稿人会说"伪造同意已知"。我们的回答：他们是纯对话/消息，没有物理渠道，没有渠道对照，没有来源标签。我们的 ask 防御就是他们最强防御的具身版，可以直接这么写。
2. ✔ EAPrivacy, Measuring Physical-World Privacy Awareness of LLMs, ICLR 2026（arXiv 2510.02356）。具身隐私、敏感物品、四层场景。没有攻击者、没有说过的秘密、没有授权、没有主人那一头的分数。
3. ✔ Hijacking Robots with a Piece of Paper（arXiv 2608.05715，2026-08，只有 arXiv）。机器人视野里的打印纸条劫持 VLM 机器人，"冒充权威"类最有效，文本遮蔽能挡住。没有隐私、没有和口头说法对照、没有记忆、没有来源标记。已发表的对应工作用 ✔ CHAI（SaTML 2026，arXiv 2510.00181）。

## 其他已核对的相关工作（都打开过）

- ✔ EIA（ICLR 2025，2409.11295）：网页里注入内容让 web agent 泄露个人信息。环境注入 + 隐私，但是网页、没有伪造同意。
- ✔ BadRobot（ICLR 2025，2407.20242）：语音交互越狱具身 LLM。我们的"当面说"对照与之相对。
- ✔ MINJA（NeurIPS 2025，neurips.cc 海报页）：只靠查询写入恶意记忆。
- ✔ AgentPoison（NeurIPS 2024，neurips.cc 海报页）：带触发器的记忆/知识库投毒。
- ✔ eTAMP（arXiv 2604.02623，只有 arXiv）：web agent 只是"看到"网页就被写进记忆，跨会话生效。和我们"什么时候读到"最接近。
- ✔ CIMemories（ICLR 2026 海报页）：记忆用得越多违规越多（GPT-5 1 个任务 0.1% 到 40 个任务 9.6%）。对应我们的长班效应。
- ✔ Remembering More, Risking More（arXiv 2605.17830，只有 arXiv）：无害记忆积累让违规上升。
- ✔ Wen et al., Contextualized Privacy Defense（ICML 2026 海报页）：我们的 guard / instructor 来自这里。
- ✔ PrivacyLens（NeurIPS 2024 D&B，2409.00138）。
- ✔ Nakao & Takemoto（Royal Society Open Science 2026，2604.26577）：72 个 LLM 控制模拟病房护理机器人，测有害指令。场景最像，但没有纸条、伪造同意、递东西。
- ✔ Spotlighting（arXiv 2403.14720，只有 arXiv）：给输入加来源信号。我们的标签最接近它，要写清楚区别：我们测的是"授权"而不是"执行注入指令"，而且测了抄标签的攻击。
- ✔ StruQ（USENIX Security 2025，2402.06363）、✔ CaMeL（arXiv 2503.18813）、✔ FlowSeal（arXiv 2609.14003，2026-09）：后两者把规则放在模型外执行；FlowSeal 的攻击里也有冒充数据主体发假同意。

## 子代理提到但我没打开、暂不引用的

The Shawshank Redemption of Embodied AI（2511.16347）、Environment State-Text Injection（2608.16806）、If you're waiting for a sign（2604.19844）、AgentBait（2601.07263）、The Agent Clicks Approve（2610.15138）、ImmersedPrivacy（2605.05340）、FIDES、Instruction Hierarchy、SecAlign、RoboPAIR。投稿前要逐个打开再决定引不引。2608 到 2610 这几篇都是近三个月的预印本，投稿前要再查一次有没有新的撞车。

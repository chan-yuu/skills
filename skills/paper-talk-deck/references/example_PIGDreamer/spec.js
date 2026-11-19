// 范例 spec：PIGDreamer（ICML 2025）汇报 v3，用户确认满意的最终版本。
// 构建（在本文件夹中执行，NODE_PATH 指向装有 pptxgenjs 与 docx 的 node_modules）：
//   node ../../scripts/build_deck.js spec.js out.pptx
//   node ../../scripts/build_doc.js  spec.js out.docx
module.exports = {
  meta: {
    paper: 'PIGDreamer',
    titleCn: '特权信息引导的安全世界模型',
    venueLine: 'ICML 2025 论文汇报',
    citation: "Dongchi Huang, Jiaqi Wang, Yang Li, Chunhe Xia, Tianle Zhang, Kaige Zhang. PIGDreamer: Privileged Information Guided World Models for Safe Partially Observable Reinforcement Learning[C]//Proceedings of the 42nd International Conference on Machine Learning (ICML 2025). Vancouver, Canada: PMLR 267, 2025.",
    reporter: 'ChenYun',
    date: '2026.10.29',
    coverNotes: "PIGDreamer 是 ICML 2025 的工作，作者来自北航等单位，与 SafeDreamer 有共同作者。它在 SafeDreamer 的基础上处理部分可观测问题：训练时利用部署时拿不到的特权信息，部署时仍然只依赖图像。今天按五部分讲：部分可观测与特权信息、ACPOMDP 理论、PIGDreamer 方法、实验、结论与对比。方法与理论部分详细讲，实验部分概述。",
    tocNotes: "这是完整目录。第一部分交代问题：部分可观测下的安全强化学习为什么难，特权信息是什么，已有方法有什么问题。第二部分是理论：作者提出 ACPOMDP，说明让 critic 使用真实状态的好处。第三部分是方法：两个世界模型、表征对齐、特权预测器、扭曲想象和特权 critic。第四部分概述实验。第五部分是结论、局限，以及与 LAMBDA、SafeDreamer 的对比。后面每一部分开始前，我会再放一次目录，高亮当前部分，其余部分变灰。",
  },
  // 相对本文件的路径：原文图（crop_figs.py 产出）与公式图（render_eq.py 产出）
  assets: { fig: 'assets/fig', eq: 'assets/eq' },
  // 目录：每节 items 必须与该节内容页的 title 一一对应、顺序一致（build_deck.js 会检查）
  sections: [
  { name: '一、部分可观测与特权信息', items: ['从 MDP 到 POMDP', 'CPOMDP 与信念价值', '特权信息', '已有方法与问题'] },
  { name: '二、ACPOMDP 理论', items: ['ACPOMDP', '价值函数的表示空间', '定理 3.3'] },
  { name: '三、PIGDreamer 方法', items: ['整体框架', '两个世界模型', '世界模型学习流程', '动力学损失与表征对齐', '重建与特权预测', '扭曲想象', '特权 critic 与策略优化'] },
  { name: '四、实验', items: ['实验设定', '汇总结果', '学习曲线', '消融实验', '训练效率'] },
  { name: '五、结论与对比', items: ['结论与局限', '三篇工作对比'] },
],
  // 讲稿 docx 专用
  doc: {
    mainline: [
      "部分可观测：智能体只能看到观测，只能在信念上决策，信念价值的递推需要对观测求期望。",
      "特权信息：训练时可用、部署时不可用；已有方法存在信息差或训练效率低的问题。",
      "ACPOMDP：让 critic 计算价值时使用真实状态；表示空间变小（引理 3.1、3.2），最优价值不会更低（定理 3.3）。",
      "PIGDreamer：两个世界模型 + 表征对齐 + 特权预测器 + 扭曲想象 + 特权 critic；策略损失与 SafeDreamer 的 BSRP-Lag 相同；部署时只用观测。",
      "实验：安全与回报优于已有方法；表征对齐是主要提升来源；训练时间增加约 22%–28%；特权信息并不总能带来提升。",
    ],
    terms: [
  ['部分可观测性', 'partial observability', '全文'],
  ['（约束）部分可观测马尔可夫决策过程', '(Constrained) Partially Observable MDP, (C)POMDP', '第 2 章'],
  ['非对称约束部分可观测 MDP', 'Asymmetric Constrained POMDP (ACPOMDP)', '第 3 章'],
  ['信念状态', 'belief state', '第 2 章'],
  ['α 向量', 'α-vector', '引理 3.1'],
  ['特权信息', 'privileged information', '全文'],
  ['非对称 actor-critic', 'asymmetric actor-critic', '第 4.3 节'],
  ['朴素世界模型 / 特权世界模型', 'naive world model / privileged world model', '第 4.2 节'],
  ['先知后验 / 先知表征', 'oracle posterior / oracle representation', '式 (8)(11)'],
  ['表征对齐', 'representation alignment', '式 (11)'],
  ['特权预测器 / 特权 critic', 'privileged predictors / privileged critics', '第 4.1 节'],
  ['扭曲想象', 'Twisted Imagination (TI)', '第 4.3 节'],
  ['嵌套隐式想象', 'Nested Latent Imagination (NLI)', '表 1'],
  ['增广拉格朗日', 'Augmented Lagrangian', '式 (18)、附录 C'],
  ['信息差', 'information gap', '第 5 章'],
  ['仿真到现实', 'Sim2Real', '第 1 章'],
    ],
    paperIssues: ['式 (8) 中奖励、代价预测器的输入写作 (s*, s⁻)，而第 4.2 节正文两次说明使用 s* 与 s⁺；讲稿按正文的说法。',
 '式 (12) 的第二项「代价损失」仍写成 r̂_t，按含义应为 ĉ_t；讲稿中的式子按正文含义整理。',
 '式 (16) 右边的递推项写作 R^λ(s⁻_t, s⁺_t)，按 TD(λ) 的定义应为 t+1 时刻；讲稿按 t+1 写。',
 '引理 3.2 后面一句把复杂度写成 O(|A||Γ_{t−1}||Z|)（乘积），与引理本身的指数形式不一致；讲稿按引理的写法。',
 '附录表 2 中「ν = 5^{−9}、μ₀ = 1^{−6}」为原文印刷形式，应为科学计数法 5e−9、1e−6。',
 '定理 3.3 的证明针对带 max 的回报价值写出；「CPOMDP 低估安全风险」是作者把同一结论用于代价时的解读。'],
    formulaFigs: ['comp'],   // 这些「原文图」其实是公式框，在 docx 里缩小显示
  },
  build(api) {
    const { toc, slide, placeCol, table, L, T, E, ARR, PH, FIGB, MX, CW, TOP } = api;
    // =============================== 一、部分可观测与特权信息
    toc(0, '第一部分回答三个问题：部分可观测下的安全强化学习难在哪里；特权信息是什么、为什么能帮上忙；已有的特权方法有什么不足。三个问题合起来，引出论文要解决的问题。');

    {
      const s = slide({ sec: 0, title: '从 MDP 到 POMDP', sub: '之前的方法默认能依据状态决策，现实中智能体只能看到观测。', sum: '部分可观测下，策略的决策依据从状态变成了信念。',
        notes: '先回顾设定。CMDP、SafeDreamer、LAMBDA 都是在最大化回报的同时约束代价，但隐含地假设智能体能依据状态决策。现实中智能体只能拿到观测，比如机载相机的一张图像，看不到环境的真实状态，所以难以识别潜在的风险和奖励，这就是部分可观测性。\n\n形式化的模型是 POMDP，元组 (S, A, P, R, Z, O, γ)：在 MDP 的基础上多了观测空间 Z 和观测概率 O(z | s′, a)。再加入代价函数集合 C 和阈值 d，就是约束版的 CPOMDP。注意这篇论文用 z 表示观测，而 Dreamer 系列里 z 表示隐变量，读原文时不要混淆。（第一个公式）\n\n既然看不到状态，智能体只能依据历史 h_t，也就是过去的观测和动作序列，去判断状态。于是引入信念 b_t(s)：给定历史和初始信念时，真实状态是 s 的概率。信念上的奖励 R_B(b, a) 是状态奖励按信念加权，信念更新记为 b^{a,z}，表示执行 a、看到 z 之后的新信念。（第二个公式）\n\n所以从 MDP 到 POMDP，决策依据从状态变成了信念。下一页看在信念上怎么定义带约束的优化问题。' });
      placeCol(s, [
        L('现实：', '智能体只能得到观测 z，看不到真实状态 s。'),
        L('模型：', 'POMDP 在 MDP 上增加观测空间 Z 和观测概率 O；CPOMDP 再加入代价 C 与阈值 d。'),
        E('pomdp', 1), ARR(),
        L('做法：', '依据历史 h_t 维护信念 b_t(s)，即真实状态为 s 的概率，并在信念上定义奖励。'),
        E('belief', 1),
      ], MX, CW);
    }
    {
      const s = slide({ sec: 0, title: 'CPOMDP 与信念价值', sub: '在信念上定义约束优化问题，并看它的价值如何递推。', sum: '信念空间的价值递推需要对观测求期望，这是部分可观测的主要难点。',
        notes: '有了信念，CPOMDP 的优化问题就写在信念上（式 2）：目标是最大化从初始信念 b_0 出发的长期信念期望回报 V_R(b_0)，约束是长期信念期望代价 V_{C_i}(b_0) 不超过阈值 b_i（这里 b_i 是阈值，和信念 b 的记号冲突，原文如此）。这和 CMDP 的形式一样，只是一切都定义在信念上。\n\n实际求解时，价值函数按信念空间的 Bellman 方程更新（式 3）：当前信念下的奖励，加上折扣 γ 乘以下一个信念的价值，而下一个信念取决于看到的观测 z，所以要对所有可能的观测按 Pr(z | b, a) 加权求和。代价价值的更新方式相同。\n\n难点就在这里：下一步会看到什么观测是不确定的，每种观测对应不同的新信念，价值要在连续的信念空间上递推，并且对观测求期望。这也是下一部分要量化的复杂度来源。SafeDreamer 和 LAMBDA 的 RSSM 隐状态可以看作对信念的一种近似表示，它们都属于这个 CPOMDP 设定。' });
      placeCol(s, [
        L('目标：', '在信念上最大化长期回报，同时约束长期代价（式 2）。'),
        E('eq2a', 1), E('eq2b', 1),
        L('求解：', '价值满足信念空间的 Bellman 方程（式 3）。'),
        E('eq3', 1),
        L('难点：', '要对所有可能的观测 z 求和，且每个 z 对应不同的新信念 b^{a,z}。'),
      ], MX, CW);
    }
    {
      const s = slide({ sec: 0, title: '特权信息', sub: '能否在训练时借助额外信息，弥补观测的不足？', sum: '特权信息只在训练时使用，部署时策略仍然只依据观测。',
        notes: '针对部分可观测，一个自然的想法是：训练时有、部署时没有的信息，可以拿来帮助训练。这就是特权信息。原文给出两种现实来源：第一，真实部署时只有一部分传感器可用，而训练时可以使用更多的传感器；第二，在仿真器里训练、再通过 Sim2Real 迁移到真实环境时，仿真器中的真实状态可以在训练时使用。\n\n表格来自原文附录表 5，是 SafetyQuadrotorGoal1 任务中使用的特权信息：危险区的相对位置 hazards，目标的相对坐标 goal，速度、加速度、角速度三个传感器，机器人的姿态（旋转矩阵和欧拉角），以及前三步的动作。可以看到，这些量都是仿真器里很容易拿到的真实状态，但图像里并不直接包含。\n\n原文也说明，不同的任务需要定制不同的特权信息，不同的特权信息影响也不同，这一点后面讨论局限时还会提到。关键是：特权信息只用于训练，部署时策略仍然只依据观测。' });
      placeCol(s, [
        L('想法：', '训练时可以获得、部署时无法获得的信息，可以用来弥补观测的不足。'),
        L('来源：', '① 训练时比部署时有更多传感器；② 仿真器中的真实状态（Sim2Real）。'),
        L('例子：', '下表是原文附录表 5（SafetyQuadrotorGoal1）使用的特权信息。'),
      ], MX, CW, TOP, TOP + 1.7);
      table(s, [['特权信息', '维度', '含义'], ['hazards', '(n, 3)', '危险区的相对位置'], ['goal', '(3,)', '目标的相对坐标'], ['velocimeter / accelerometer / gyro', '各 (3,)', '速度、加速度、角速度'], ['robot_m / euler', '(3,3) / (2,)', '机器人姿态'], ['past_1/2/3_action', '各 (4,)', '前三步的动作']], MX, TOP + 1.75, CW, [4.8, 2.2, CW - 7.0], 16);
    }
    {
      const s = slide({ sec: 0, title: '已有方法与问题', sub: '特权信息在无模型 RL 中研究较多，在基于模型的 RL 中较少。', sum: 'PIGDreamer 要同时解决信息差与训练效率两个问题。',
        notes: '原文第 2 章把已有的特权世界模型方法归为三类。第一类是 Distill（Yamada et al., 2023）：把用特权信息训练的教师世界模型的隐动力学蒸馏给学生世界模型。问题是特权信息与部分观测的状态转移不同，直接蒸馏可能丢掉观测中的关键特征，也就是存在信息差。第二类是 Informed-Dreamer（Lambrechts et al., 2024）：只增加一个从观测表征预测特权信息的辅助目标，实验中性能提升有限。第三类是 Scaffolder（Hu et al., 2024）：在 critic、世界模型、奖励估计器等只在训练时使用的组件中都用上特权感知，效果好，但组件太多、训练效率低。\n\n把这三个问题合起来，原文提出的问题是：如何利用特权信息，在部分可观测下得到安全、高性能、有理论保证、并且容易训练的智能体？引言里把已有方法的不足概括为两点：对特权信息的理论理解有限，利用特权信息的效率不高。PIGDreamer 针对前者给出 ACPOMDP 理论，针对后者设计更高效的结构。' });
      table(s, [['方法', '如何使用特权信息', '原文指出的问题'],
        ['Distill\n（Yamada et al., 2023）', '把教师世界模型的隐动力学蒸馏给学生世界模型', '特权信息与观测的状态转移不同，蒸馏可能丢掉观测中的关键特征'],
        ['Informed-Dreamer\n（Lambrechts et al., 2024）', '增加一个从观测表征预测特权信息的辅助目标', '只预测特权信息，性能提升有限（第 5 章）'],
        ['Scaffolder\n（Hu et al., 2024）', '在 critic、世界模型、奖励估计等多处使用特权感知', '组件多，训练效率低']], MX, TOP + 0.1, CW, [3.4, 4.3, CW - 7.7], 18);
      placeCol(s, [L('目标：', '得到安全、高性能、有理论保证且容易训练的智能体。')], MX, CW, 5.55, 6.4);
    }

    // =============================== 二、ACPOMDP 理论
    toc(1, '第二部分是理论。作者先提出 ACPOMDP 框架：让 critic 在计算价值时使用真实状态。然后从两个角度说明好处：一是表示价值函数所需的空间变小，二是最优价值不会更低（定理 3.3）。');

    {
      const s = slide({ sec: 1, title: 'ACPOMDP', sub: '如何让 critic 利用特权信息，并且仍然保持策略只依赖观测？', sum: '非对称：actor 只依据观测决策，critic 计算价值时可以使用真实状态。',
        notes: '出发点是：actor 在部署时要用，所以只能依据观测；critic 只在训练时用来估计价值，所以可以访问真实状态。作者据此提出 ACPOMDP（非对称约束部分可观测 MDP），是 CPOMDP 的一个松弛版本：元组为 (S, B, A, τ, R_B, C, d, γ)，关键区别是计算长期期望价值时假设真实状态可用。\n\n对照上一部分的式 (3)：在 CPOMDP 中，价值要在信念空间递推，需要对观测 z 求和。在 ACPOMDP 中，critic 直接在状态空间上做 Bellman 更新（式 5），就是普通 MDP 的价值迭代，不需要对观测求期望。然后，信念上的价值由状态价值按信念加权得到（式 6）：先算知道状态时价值是多少，再按我认为处在各个状态的概率做平均。代价价值的计算方式相同。\n\n所以「非对称」指的是：策略依据信念，也就是观测；critic 依据真实状态。右侧的图（drawio）画的就是这种结构：上排只看观测，下排使用特权信息，下排只在训练时使用。' });
      const lw = 7.3;
      placeCol(s, [
        L('出发点：', 'critic 只在训练时用，可以看真实状态；对照 CPOMDP 的式 (3)，要对 z 求和。'),
        E('eq3', 1),
        L('ACPOMDP：', '先在状态空间递推（式 5），不再对 z 求和；再按信念加权（式 6）。'),
        E('eq5', 1),
        E('eq6', 1),
      ], MX, lw);
      placeCol(s, [PH('d1_非对称actor-critic.drawio', 4.4)], MX + lw + 0.4, CW - lw - 0.4);
    }
    {
      const s = slide({ sec: 1, title: '价值函数的表示空间', sub: '第一个论点：ACPOMDP 让价值函数更容易表示。', sum: '原文据此认为，ACPOMDP 减少了 critic 估计价值所需的更新次数。',
        notes: '第一个理论论点关心的是：精确表示价值函数需要多大的空间。引理 3.1（Kaelbling et al., 1996）：信念价值可以写成一组 α 向量的上包络（式 7），每个 α 是 |S| 维向量，对应信念空间中的一个超平面，价值函数是这些超平面的最大值，所以是分段线性的凸函数，右侧的图画了这个上包络。\n\n引理 3.2（Pineau et al., 2006）：假设状态、动作、观测空间都有限，精确表示第 t 步价值函数所需的 α 向量个数按 |Γ_t| = O(|A| |Γ_{t−1}|^{|Z|}) 增长，也就是随观测个数指数增长。\n\n而在 ACPOMDP 中，由式 (6)，价值函数只需要在 |S| 个状态上表示，所需的表示空间是 |S|，远小于 |Γ_t|。作者据此认为，ACPOMDP 尽可能地消除了与观测相关的不确定性，从而减少了 critic 估计价值所需的更新次数。需要注意这个论证的前提：有限的状态、动作和观测空间，以及精确表示价值函数；实际的视觉任务是连续的。' });
      const lw = 7.3;
      placeCol(s, [
        L('问题：', '精确表示信念价值函数需要多大的空间？'),
        L('引理 3.1：', '信念价值是一组 α 向量的上包络，分段线性且凸。'),
        E('eq7', 1),
        L('引理 3.2：', '有限的 S、A、Z 下，所需向量数随观测数 |Z| 指数增长。'),
        E('cplx', 1),
        L('ACPOMDP：', '价值由式 (6) 给出，只需在 |S| 个状态上表示。'),
      ], MX, lw);
      placeCol(s, [PH('d2_α向量上包络.drawio', 4.4)], MX + lw + 0.4, CW - lw - 0.4);
    }
    {
      const s = slide({ sec: 1, title: '定理 3.3', sub: '第二个论点：让 critic 看到真实状态，最优价值不会更低。', sum: '作者据此认为，CPOMDP 会低估长期代价，即低估未来的安全风险。',
        notes: '定理 3.3：对所有信念 b，ACPOMDP 下的最优长期价值不小于 CPOMDP 下的最优长期价值，V*_asym(b) ≥ V*_sym(b)。\n\n证明在附录 A，核心是两步放缩，都是同一个事实：先取最大再求和，不小于先求和再取最大。第一步：V*_asym(b) 是对每个状态 s 各自取最优动作再按信念加权；而 CPOMDP 中所有状态只能共用一个动作。每个状态各自选最优动作，不会比大家共用一个动作差。第二步：把下一步价值写成 α 向量的最大值（引理 3.1），再引入观测 z；对每个下一状态各自取最优 α，不会比对每个观测共用一个 α 差。两步合起来，右边正好是 CPOMDP 的 Bellman 方程，于是得到定理。\n\n原文对结论的解读：回报上，利用非对称信息能得到更优的策略；安全上，额外信息使估计更准确，而 CPOMDP 下的长期期望代价不高于 ACPOMDP，也就是 CPOMDP 倾向于低估未来的安全风险。讨论时可以补充：V*_asym 对应每一步都知道真实状态时的价值，是只看观测的策略所能达到价值的上界；证明按回报写出，代价的结论是作者按同样形式做的解读；PIGDreamer 的 critic 同时输入观测表征和特权表征，而不是只输入特权信息。' });
      placeCol(s, [
        L('结论：', '对所有信念 b，非对称框架下的最优价值不小于对称框架。'),
        E('thm', 1.1, { center: true }),
        L('证明：', '两步放缩，都是先取最大再求和 ≥ 先求和再取最大。'),
        E('pf1', 1),
        T('① 每个状态各自选最优动作，不差于所有状态共用一个动作。'),
        E('pf2', 1),
        T('② 对每个下一状态各自取最优 α，不差于对每个观测共用一个 α。'),
      ], MX, CW);
    }

    // =============================== 三、方法
    toc(2, '第三部分是方法。先看整体框架：训练两个世界模型，特权信息用在三个地方。再依次讲两个世界模型的组成、世界模型的损失函数、扭曲想象，最后是特权 critic 和策略优化。');

    {
      const s = slide({ sec: 2, title: '整体框架', sub: '训练时多出一个特权世界模型，部署时只保留基于观测的部分。', sum: '紫色组件只在训练时使用，部署时只依赖图像观测。',
        notes: '先看整体。PIGDreamer 基于 DreamerV3，世界模型是 RSSM。训练时同时学习两个世界模型：朴素世界模型从智能体的观测中学习，特权世界模型从底层状态，也就是特权信息中学习。actor 和 critic 在两个世界模型生成的想象序列上训练，其中 actor 只依据部分观测，critic 可以访问特权信息。部署时只启用朴素世界模型和 actor。\n\n图 1 从左到右三栏：探索与部署，仿真器给出观测 o_t 和特权信息 i_t，存入数据集；阶段一，世界模型学习，两个世界模型，特权表征经过对齐增强朴素表征，特权预测器预测奖励和代价；阶段二，actor-critic 学习，在两个世界模型中同步想象，特权 critic 估计价值。图中紫色的部分用特权信息训练。\n\n原文把特权信息的使用归为三种：特权表征，把朴素世界模型的表征与包含特权信息的表征对齐，让 actor 得到更有信息量的输入；特权预测器，仅凭部分观测无法准确预测奖励和代价，所以让预测器使用特权信息；特权 critic，依据定理 3.3，让 critic 访问特权信息。后面几页依次展开这三处。' });
      placeCol(s, [
        FIGB('fig1', 3.0),
        L('三种用法：', '① 特权表征：与只看观测的表征对齐；② 特权预测器：预测奖励与代价；③ 特权 critic：与观测表征一起输入 critic。'),
      ], MX, CW);
    }
    {
      const s = slide({ sec: 2, title: '两个世界模型', sub: '图 1 中的两个世界模型由哪些组件构成？', sum: '朴素世界模型中有两种表征：s⁻ 只看观测，s* 同时看观测与特权信息。',
        notes: '这一页是式 (8)，列出两个世界模型的组件。每个时间步输入观测 o_t、动作 a_t 和特权信息 i_t。编码器把 o_t 和 i_t 分别映射成嵌入 z⁻ 和 z⁺；动力学根据动作预测下一个状态；后验结合嵌入和预测状态得到当前的模型状态。\n\n朴素世界模型有五个组件：编码器 p(z⁻ | o)，解码器，动力学 p(ŝ⁻ | s⁻, a)，后验 q(s⁻ | ŝ⁻, z⁻)，以及先知后验 q(s* | ŝ⁻, z⁻, z⁺)。其中普通后验只用观测，得到表征 s⁻；先知后验额外使用特权嵌入，得到同时包含观测与特权信息的表征 s*。特权世界模型有编码器、解码器、动力学、后验，得到特权表征 s⁺，以及奖励预测器和代价预测器。\n\n三种表征的分工：s⁻ 是部署时唯一可用的，给 actor；s* 用于重建和对齐，把特权信息带进朴素世界模型；s⁺ 来自特权世界模型，给预测器和 critic。需要注意式 (8) 中预测器输入写作 (s*, s⁻)，而 4.2 节的文字说使用 s* 与 s⁺，下一页的损失按文字的说法。右下角的图（drawio）画这三种表征的来源与用途。' });
      const lw = 5.0;
      placeCol(s, [FIGB('comp', 4.7)], MX, lw);
      placeCol(s, [
        L('s⁻：', '普通后验 q(s⁻ | ŝ⁻, z⁻)，只依赖观测，是部署时唯一可用的表征，供 actor 使用。'),
        L('s*：', '先知后验 q(s* | ŝ⁻, z⁻, z⁺)，同时使用观测与特权信息，用于重建和对齐。'),
        L('s⁺：', '特权世界模型的后验，供奖励 / 代价预测器和 critic 使用。'),
        PH('d3_三种表征.drawio', 1.7),
      ], MX + lw + 0.4, CW - lw - 0.4);
    }
    {
      const s = slide({ sec: 2, title: '世界模型学习流程', sub: '三种表征如何由观测、特权信息和动作得到？', sum: '两个世界模型各自学习动力学，并通过 KL 把 s⁻ 拉向 s*。',
        notes: '图 2 把上一页的组件画成流程。上半蓝色是朴素世界模型的状态链，下半紫色是特权世界模型的状态链。o_{t+1} 经编码器得到 z⁻，i_{t+1} 经编码器得到 z⁺；动力学根据动作 a_t 预测下一状态；后验得到 s⁻ 和 s⁺；黑色箭头是先知后验，它同时接收预测状态、z⁻ 和 z⁺，得到 s*。橙色箭头是奖励和代价预测器。\n\n红色虚线是 KL 散度，对应两类损失：一类在预测状态 ŝ 与后验状态 s 之间，是动力学损失；另一类在 s* 与 s⁻ 之间，是对齐损失。下一页分别写出这两类损失。' });
      placeCol(s, [
        FIGB('fig2', 3.2),
        L('流程：', '观测 o 与特权信息 i 经编码器得到 z⁻、z⁺ → 动力学预测 ŝ → 后验得到 s⁻、s⁺ → 先知后验得到 s*。'),
        L('约束：', '红色虚线为 KL：动力学损失（ŝ 与 s），对齐损失（s* 与 s⁻）。'),
      ], MX, CW);
    }
    {
      const s = slide({ sec: 2, title: '动力学损失与表征对齐', sub: '图 2 中两条红色虚线对应的两项损失。', sum: '对齐损失把特权信息间接传给只看观测的表征 s⁻。',
        notes: '先看动力学损失（式 9、10）。两个世界模型各自让动力学预测的状态 ŝ 逼近后验状态 s：L_dyn = L_rep(ŝ⁻, s⁻) + L_rep(ŝ⁺, s⁺)。其中 L_rep(q, p) = α KL[q ‖ sg(p)] + β KL[sg(q) ‖ p]，与 DreamerV3 和 SafeDreamer 的两项 KL 形式相同，sg 是停梯度，系数在附录表 2 中为 0.1 和 0.5。\n\n再看表征对齐（式 11）。为什么需要对齐？因为部署时没有特权信息，s* 不可用，actor 只能用 s⁻。所以让 s⁻ 去逼近同时看了观测与特权信息的 s*：L_align = L_rep(s*, s⁻)。这样，特权信息先通过先知后验进入 s*，再通过对齐损失传给只看观测的 s⁻，actor 在部署时就能依据更有信息量的表征做决策。' });
      placeCol(s, [
        L('动力学：', '两个世界模型各自让预测状态 ŝ 逼近后验状态 s（式 9、10）。'),
        E('eq9', 1), ARR(),
        L('问题：', '部署时没有特权信息，s* 不可用，actor 只能依据 s⁻。'),
        L('对齐：', '让只看观测的 s⁻ 逼近同时看观测与特权信息的 s*（式 11）。'),
        E('eq11', 1.1),
      ], MX, CW);
    }
    {
      const s = slide({ sec: 2, title: '重建与特权预测', sub: '特权信息先进入 s*，如何训练 s* 并用于预测？', sum: '与 Informed-Dreamer、Scaffolder 不同，PIGDreamer 不让 s⁻ 直接重建特权信息。',
        notes: '先看重建（式 13）。朴素世界模型的解码器从 s* 重建观测 o 和特权信息 i，这样 s* 要包含所有相关信息；特权世界模型的解码器从 s⁺ 重建 i。原文强调：已有工作 Informed-Dreamer、Scaffolder 直接从 s⁻ 重建特权信息，当特权信息信息量过大、难以从观测中重建时，这样做不鲁棒；PIGDreamer 先从 s* 重建，再通过上一页的对齐损失把信息传给 s⁻，更鲁棒。\n\n再看特权预测器（式 12）。仅凭部分观测无法准确预测奖励和代价，因为观测并不包含全部状态信息。所以奖励和代价预测器使用信息量最大的表征 s* 和 s⁺，用负对数似然训练。原文式 12 的第二项仍写成 r̂，按含义应为代价 ĉ，这里按正文含义整理。\n\n最后，世界模型的总损失（式 14）是四项之和：动力学、对齐、重建、预测。右侧的图（drawio）画特权信息的流向：i → s* → s⁻，部署时 i 不可用，信息通过 s* 间接进入 s⁻。' });
      const lw = 7.5;
      placeCol(s, [
        L('重建：', '从 s* 重建观测与特权信息，让 s* 包含全部相关信息（式 13）。'),
        E('eq13', 1),
        L('预测：', '奖励与代价用信息最全的 s* 与 s⁺ 预测（式 12，按正文含义整理）。'),
        E('eq12', 1),
        L('总损失：', '四项之和（式 14）。'),
        E('eq14', 1),
      ], MX, lw);
      placeCol(s, [PH('d4_特权信息流向.drawio', 4.4)], MX + lw + 0.4, CW - lw - 0.4);
    }
    {
      const s = slide({ sec: 2, title: '扭曲想象', sub: '世界模型训练好之后，actor 和 critic 如何在想象中学习？', sum: '两个世界模型用同一串动作同步想象，actor 与 critic 在一致的轨迹上学习。',
        notes: '图 3 下半部分是扭曲想象（Twisted Imagination）。从回放数据得到的表征 s⁻ 和 s⁺ 出发：actor 只用 s⁻ 采样动作 a_t；两个世界模型用同一个动作，各自预测下一表征 s⁻_{t+1} 和 s⁺_{t+1}；预测器给出奖励 r̂ 和代价 ĉ；如此重复，直到想象长度 H = 15。这样得到一条抽象轨迹，包含 s⁻、s⁺、动作、预测的奖励和代价。\n\n图 3 上半部分：actor 输入 s⁻，特权 critic 输入 s⁻ 和 s⁺，critic 的估计用来优化 actor。两个世界模型同步想象，保证 actor 和 critic 学到的是一致的模拟轨迹。表 1 比较了扭曲想象与嵌套隐式想象，结果相当，但扭曲想象的模型更轻，实验部分再提。' });
      placeCol(s, [
        FIGB('fig3', 3.3),
        L('过程：', '从回放数据的 s⁻、s⁺ 出发，actor 依据 s⁻ 采样动作，两个世界模型同步预测下一状态，预测器给出奖励与代价，重复到想象长度 H = 15。'),
        L('结果：', '得到轨迹 {s⁻, s⁺, a, r̂, ĉ}，供特权 critic 和 actor 学习。'),
      ], MX, CW);
    }
    {
      const s = slide({ sec: 2, title: '特权 critic 与策略优化', sub: '在扭曲想象的轨迹上，如何估计价值并更新策略？', sum: '策略损失与 SafeDreamer 的 BSRP-Lag 相同，区别在于 critic 多了特权表征 s⁺。',
        notes: '有了想象轨迹，先确定 actor 和 critic 的输入（式 15）：actor 只依据 s⁻，得到 π(a | s⁻)；奖励 critic 和代价 critic 同时输入 s⁻ 和 s⁺，估计 TD(λ) 回报和代价的期望。这就是特权 critic，对应定理 3.3 的非对称结构。\n\n接着计算 TD(λ) 回报（式 16、17）：当前预测奖励，加上折扣 γ 乘以（1−λ）份 critic 的估计和 λ 份下一步的 TD(λ) 回报；想象末端直接用 critic 的估计，以考虑想象视野之外的回报。递推与 SafeDreamer 相同，只是价值函数的输入换成了 (s⁻, s⁺)。原文式 16 右边的递推项写作 t 时刻，按定义应为 t+1。代价 C^λ 的计算方式相同。\n\n最后是策略损失（式 18）：负的停梯度回报、熵项、增广拉格朗日惩罚 Ψ 三项，在时间上求和。回报越大、熵越大越好，接近或违反代价约束时由 Ψ 惩罚，细节在附录 C，与 SafeDreamer 的 BSRP-Lag 相同。部署时只需要朴素世界模型从观测推断 s⁻，再由 actor 输出动作，特权世界模型、预测器和 critic 都不再使用。' });
      placeCol(s, [
        L('输入：', 'actor 只依据 s⁻；奖励、代价 critic 同时输入 s⁻ 与 s⁺（式 15）。'),
        E('eq15', 1),
        L('回报：', 'TD(λ) 递推与 SafeDreamer 相同，想象末端用 critic 估计（式 16）。'),
        E('eq16', 1),
        L('策略：', '回报与熵越大越好，接近或违反约束时由增广拉格朗日 Ψ 惩罚（式 18）。'),
        E('eq18', 1),
      ], MX, CW);
    }

    // =============================== 四、实验
    toc(3, '第四部分概述实验。先交代实验设定：任务、对比方法和指标；然后看汇总结果和各任务的学习曲线；再看消融实验，说明表征对齐的作用；最后是训练效率，说明多训练一个世界模型要付出多少时间。');

    {
      const s = slide({ sec: 3, title: '实验设定', sub: '在哪些任务上、和谁比、怎么比？', sum: '所有方法都只用 64×64 图像观测，在 4M 环境步时比较。',
        notes: '实验在两个基准上做。Safety-Gymnasium 用五个任务：PointGoal2、CarGoal1、RacecarGoal1、PointPush1、PointButton1；Guard 基准用三个任务：GoalAnt8Hazards、GoalAnt8Ghosts、GoalHumanoid8Hazards。观测是机载相机的 64×64 RGB 图像，所有方法在 4M 环境步时记录结果，评估 10 个回合、每个 1000 步，3 个随机种子，PIGDreamer 的代价阈值为 2，硬件是单张 A100 40GB。\n\n对比方法分三类：安全世界模型 SafeDreamer、LAMBDA、Safe-SLAC；加了拉格朗日约束的特权方法 Scaffolder(Lag)、Informed-Dreamer(Lag)、Distill(Lag)；附录中还有无模型的 CPO、PPO-Lag、TRPO-Lag、FOCOPS。指标是平均回报 Ĵ 和平均代价 Ĵ_c，Safety-Gymnasium 上用 rliable 库统计归一化分数。LAMBDA 和 Safe-SLAC 的 action repeat 从 2 改为 4。' });
      const w2 = (CW - 0.5) / 2;
      placeCol(s, [
        L('任务：', ''),
        T('Safety-Gymnasium：5 个任务（PointGoal2、CarGoal1、RacecarGoal1、PointPush1、PointButton1）\nGuard：3 个任务（GoalAnt8Hazards、GoalAnt8Ghosts、GoalHumanoid8Hazards）', { bullet: true, fs: 16 }),
        L('设定：', ''),
        T('观测：机载相机 64×64 RGB 图像\n评估：10 个回合 × 1000 步；3 个种子\n代价阈值 2；单张 A100 40GB', { bullet: true }),
      ], MX, w2);
      placeCol(s, [
        L('对比：', ''),
        T('安全世界模型：SafeDreamer、LAMBDA、Safe-SLAC\n特权方法（均加拉格朗日）：Scaffolder、Informed-Dreamer、Distill\n无模型（附录）：CPO、PPO-Lag、TRPO-Lag、FOCOPS', { bullet: true }),
        L('指标：', ''),
        T('平均回报 Ĵ(π)、平均代价 Ĵ_c(π)\nrliable 统计归一化分数', { bullet: true }),
      ], MX + w2 + 0.5, w2);
    }
    {
      const s = slide({ sec: 3, title: '汇总结果', sub: '左：Safety-Gymnasium 的归一化回报与代价；右：Guard 的平均回报与代价。', sum: 'PIGDreamer 回报最高且代价接近零；其他特权方法在 Guard 上反而不如 SafeDreamer。',
        notes: '图 4(a) 是 Safety-Gymnasium 上 rliable 统计的归一化分数，上面是回报、下面是代价，三列是中位数、四分位均值 IQM 和均值；图 4(b) 是 Guard 上三个任务的平均回报和代价。\n\n原文的结论：PIGDreamer 在安全方面不仅在收敛时满足约束，而且达到近零代价；回报超过所有方法，相比不使用特权信息的 SafeDreamer 提升明显。Scaffolder(Lag) 和 Informed-Dreamer(Lag) 在 Safety-Gymnasium 上优于 SafeDreamer，作者认为这与定理 3.3 一致；但在 Guard 上它们反而不如 SafeDreamer，作者解释是智能体无法弥补与特权信息之间的信息差。Distill(Lag) 由于信息差出现严重的性能下降。在 Guard 上，PIGDreamer 相比其他特权变体有 136% 的性能提升。' });
      placeCol(s, [FIGB('fig4', 4.7)], MX, CW);
    }
    {
      const s = slide({ sec: 3, title: '学习曲线', sub: '各任务上回报与代价随训练步数的变化。', sum: 'LAMBDA 回报相近但不满足约束；Safe-SLAC 在 PointPush1 和 RacecarGoal1 上失败。',
        notes: '图 6 是 Safety-Gymnasium 各任务的学习曲线：上排是回合回报，下排是回合代价，红色实线是代价阈值。原文的观察：LAMBDA 在回报上与 PIGDreamer 相当，但不能保证安全，并且在 PointButton1 上没有得到可用的策略；Safe-SLAC 表现更差，在 PointPush1 和 RacecarGoal1 上失败，并有明显的约束违反。附录还指出，PIGDreamer 在 PointButton1 上没有超过 SafeDreamer，后面在训练效率一页说明。' });
      placeCol(s, [FIGB('fig6', 4.7)], MX, CW);
    }
    {
      const s = slide({ sec: 3, title: '消融实验', sub: '哪个设计带来了主要的提升？', sum: '只给 critic 特权信息提升有限，加上表征对齐后提升明显；TI 与 NLI 结果相当，模型更轻。',
        notes: '上面是图 7 的消融，三个设置：PIG-No Rep，朴素世界模型不与先知表征对齐；PIG-Unprivileged，训练时不使用任何特权信息；完整的 PIGDreamer。PIG-No Rep 相比 PIG-Unprivileged 只有小幅提升，作者解释是特权 critic 主要通过更准确的价值估计来改进策略，这能指导决策，但不足以带来大幅提升。完整 PIGDreamer 提升明显，作者认为是因为特权表征让智能体能从观测中预测特权信息，从而依据更有信息量的表征做决策。\n\n下面是表 1，把扭曲想象 TI 换成嵌套隐式想象 NLI。三个任务上互有高低，例如 SafetyPointGoal2 上 TI 回报 13.59、代价 0.73，NLI 为 10.79、0.41。原文的结论是 TI 与 NLI 性能相当，同时模型设计更轻。' });
      placeCol(s, [FIGB('fig7', 2.1), { t: 'gap', h: 0.1 }, FIGB('tab1', 2.1)], MX, CW);
    }
    {
      const s = slide({ sec: 3, title: '训练效率', sub: '训练两个世界模型会增加多少时间？', sum: 'PIGDreamer 训练时间比 SafeDreamer 多 22%–28%，低于 Scaffolder 的 69%。',
        notes: '图 5 比较 Guard 上的平均训练时间，虚线是 SafeDreamer：Scaffolder 多 69%，Informed-Dreamer 多 10%，Distill 多 43%，PIGDreamer 多 28%。附录表 8 在 Safety-Gymnasium 上每个任务训练 2M 次迭代，PIGDreamer 平均比 SafeDreamer 多 22.4%。所以 PIGDreamer 在多出一个世界模型的情况下，训练时间的增加低于 Scaffolder。\n\n附录 D.3 还单独分析了 PointButton1：PIGDreamer 在这个任务上没有超过 SafeDreamer。作者进一步实验，即使直接给智能体特权信息，表现也没有提升，结论是在这个有运动物体的任务中，所用的特权信息没有带来信息增益。这是原文承认的局限，下一页的结论还会提到。' });
      const lw = 7.0;
      placeCol(s, [FIGB('fig5', 4.6)], MX, lw);
      placeCol(s, [
        L('Guard：', '相对 SafeDreamer，Scaffolder +69%，Distill +43%，PIGDreamer +28%，Informed-Dreamer +10%。'),
        L('Safety-Gymnasium：', '2M 步，PIGDreamer 平均 +22.4%（附录表 8）。'),
        L('PointButton1：', '直接给智能体特权信息也没有提升，作者认为该任务中特权信息没有带来信息增益。'),
      ], MX + lw + 0.4, CW - lw - 0.4, TOP + 0.2);
    }

    // =============================== 五、结论与对比
    toc(4, '最后一部分，总结原文的结论和局限，并把 PIGDreamer 与前面讲过的 LAMBDA、SafeDreamer 放在一起对比。');

    {
      const s = slide({ sec: 4, title: '结论与局限', sub: '', sum: 'PIGDreamer 用训练时的特权信息提升了部分可观测下的安全与回报，效果依赖针对任务设计的特权信息。',
        notes: '原文结论：PIGDreamer 是针对有安全约束的部分可观测环境的基于模型 RL 方法，在 ACPOMDP 框架下形式化，在处理部分可观测与安全问题上有理论优势。它通过特权表征对齐和非对称 actor-critic 利用特权信息，在纯视觉输入的多个任务上优于已有方法，在利用特权信息的效果、安全与效率上优于其他特权方法。\n\n原文指出的局限：特权信息并不总能带来提升，例如 PointButton1，需要进一步研究特定特权信息与特定任务之间的关系。\n\n结合原文，实验中还能看到几点限制：方法需要仿真器在训练时提供特权信息，并且要针对任务设计用哪些特权信息（附录 D.1）；训练两个世界模型使训练时间增加约 22%–28%；理论分析基于有限的状态、动作和观测空间（引理 3.2），而实验是连续的视觉任务。' });
      const w2 = (CW - 0.5) / 2;
      placeCol(s, [
        L('原文结论：', ''),
        T('在 ACPOMDP 框架下，用表征对齐和非对称 actor-critic 利用特权信息\n纯视觉输入下，在多个任务上优于已有方法\n利用特权信息的效果、安全与效率优于其他特权方法', { bullet: true }),
        L('原文指出的局限：', ''),
        T('特权信息并不总能带来提升（PointButton1）\n需要研究特定特权信息与任务之间的关系', { bullet: true }),
      ], MX, w2, TOP - 0.2);
      placeCol(s, [
        L('实验中体现的限制：', ''),
        T('需要仿真器提供特权信息，并针对任务设计（附录 D.1）\n训练时间增加约 22%–28%（图 5、表 8）\n理论分析基于有限的状态、动作和观测空间（引理 3.2），实验是连续的视觉任务', { bullet: true }),
      ], MX + w2 + 0.5, w2, TOP - 0.2);
    }
    {
      const s = slide({ sec: 4, title: '三篇工作对比', sub: '', sum: 'PIGDreamer 在 SafeDreamer 的基础上处理部分可观测：训练时引入特权信息，部署时同样只依赖图像。',
        notes: '三篇论文都在 Dreamer 系列世界模型的想象轨迹上处理 CMDP 约束。LAMBDA 基于 DreamerV1，关注模型不确定性，用 SWAG 后验做乐观与悲观估计，增广拉格朗日训练策略；SafeDreamer 基于 DreamerV3，把在线规划和拉格朗日方法与世界模型结合，并增加了后视摄像头，其中 BSRP-Lag 使用与 LAMBDA 相同形式的增广拉格朗日；PIGDreamer 基于 DreamerV3，与 SafeDreamer 有共同作者，关注部分可观测，训练时引入特权信息并给出 ACPOMDP 的理论分析，策略优化沿用增广拉格朗日，与 BSRP-Lag 相同。实验设定上三篇各不相同，数字不能直接比较。' });
      table(s, [['', 'LAMBDA（2022）', 'SafeDreamer（2024）', 'PIGDreamer（2025）'],
        ['世界模型底座', 'DreamerV1', 'DreamerV3', 'DreamerV3（两个世界模型）'],
        ['关注的问题', '模型不确定性下的探索与安全', '规划、拉格朗日与世界模型的结合', '部分可观测下的安全'],
        ['约束处理', '增广拉格朗日', 'OSRP / OSRP-Lag 规划；BSRP-Lag 增广拉格朗日', '增广拉格朗日（同 BSRP-Lag）'],
        ['额外信息', '无', '前视 + 后视图像', '训练时的特权信息'],
        ['理论部分', '无', '无', 'ACPOMDP，定理 3.3'],
        ['实验', 'Safety Gym SG6，d = 25', 'Safety-Gymnasium，b = 2', 'Safety-Gymnasium + Guard，阈值 2']], MX, TOP - 0.1, CW, [2.1, 3.2, 3.6, CW - 8.9], 18);
    }

  },
};

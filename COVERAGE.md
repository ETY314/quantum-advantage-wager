# 收录范围与目录对照

审计日为 2026-11-30。逐项对照 Quantum Algorithm Zoo 当日页面的全部 82 个 Algorithm 标题（下表），再从 PRX 的跨模型综述扩展检索通信、流式空间、样本、线路深度和物理验证。额外回查重要经典反例、去量子化及输出改变后的结论。[Zoo 目录](https://quantumalgorithmzoo.org/) · [跨模型综述](https://doi.org/10.1103/tn89-g1xz)

每个标题至少映射到一个研究条目；这是标题层面的覆盖率。一个标题下可含多篇论文和开放子问题，映射不是等价归约证明。Q 表示原清单，X 表示补充范围；物理通道任务、严格查询分离、经典可解子族和量子原语都显式标记。本版正式分母为 Q001–Q103 与 X01–X45，共 148 项；15 项为历史口径。[核对使用的目录版本](https://github.com/stephenjordan/stephenjordan.github.io/blob/b3bc999f971144dab2a54e56e00d0b634c7d03aa/index.html)

**如何公平结算**　研究范围可以随证据扩大。赌约按双方事先约定的任务定义、精度、随机性和截止日结算；保留早期候选被经典算法追平的记录，也保留未取得进展的记录。双方若要改用研究库中的另一组任务，应先约定范围和生效日，再与旧口径并行报告。重要度、论文数量和商业价值均不调整票数。

**收录原则**　写明可随输入规模增长的任务，或有独立资源意义的物理协议。最少记录输入、输出、误差、量子与经典界（未知时记录限制）、访问方式和原始来源。量子算法比已知经典算法快只记作候选，复杂度假设、模型下界、特例证明、实验加速分别标识。

**去重原则**　同一问题换门分解、换处理器、换作者不新增问题。输入资源、目标输出或误差量词改变时，允许新增研究条目并写明关联；不因此多发赌约票。不能仅凭能归约到通用线路就把所有不同应用合为一个物理任务。

**尚未穷尽的部分**　这里没有对 Zoo 每个参考文献逐段复证，也没有穷举每种非局域博弈、连续变量能量约束、晶格模型或现实分子。对新投稿应比对最接近的现有编号、可复现的定理/实验指标、输入访问和最强经典基线；在 Git 提交中记录日期和变更原因。

| Zoo 原标题 | 对应条目 |
| --- | --- |
| Factoring | Q001、X39 |
| Discrete-log | Q002、Q003、Q010、X07 |
| Pell's Equation | Q004 |
| Principal Ideal | Q005、X08 |
| Unit Group | Q006、X08 |
| Class Group | Q007、X08 |
| Gauss Sums | Q008 |
| Primality Proving | Q014 |
| Solving Exponential Congruences | Q013 |
| Matrix Elements and Multiplicity Coefficients of Group Representations | Q009 |
| Verifying Matrix Products | Q045 |
| Subset-sum | Q084 |
| Decoding | Q015 |
| Quantum Cryptanalysis | Q001、Q002、Q003、Q012、Q017 |
| Searching | Q031、Q032 |
| Abelian Hidden Subgroup | Q018、Q019、X39 |
| Non-Abelian Hidden Subgroup | Q024、Q025、X44 |
| Bernstein-Vazirani | Q021、Q022、Q023 |
| Total Functions | X12 |
| Deutsch-Jozsa | Q020 |
| Formula Evaluation | Q035 |
| Divide-and-Conquer Algorithms | Q037、Q055 |
| Hidden Shift | Q026、Q025 |
| Polynomial interpolation | Q041 |
| Pattern matching | Q037 |
| Substring and String Rotation Problems | Q038 |
| String Compression and Edit Distance | Q039 |
| Star-Free Language Recognition | Q040 |
| Ordered Search | Q036 |
| Graph Properties in the Adjacency Matrix Model | Q050、Q051 |
| Graph Properties in the Adjacency List Model | Q051、Q052 |
| Graph Sparsification | Q053 |
| Graph Properties in the Cut-Query Model | X14 |
| Graph Reconstruction with OR and Parity Queries | X13 |
| Welded Tree | Q028 |
| Collision Finding and Element Distinctness | Q033 |
| Graph Collision | Q050 |
| Matrix Commutativity | Q047 |
| Group Commutativity | Q048 |
| Hidden Nonlinear Structures | Q027 |
| Center of Radial Function | Q056 |
| Group Order and Membership | Q029、X09 |
| Group Isomorphism | Q029 |
| Properties of Probability Distributions | Q044 |
| Finite Rings and Ideals | Q030 |
| Counterfeit Coins | Q042 |
| Matrix Rank | Q046 |
| Matrix Multiplication over Semirings | Q049 |
| Subset finding | Q034 |
| Search with Wildcards | Q042 |
| Network flows | Q052 |
| Electrical Resistance | Q054 |
| Junta Testing and Group Testing | Q043、Q042 |
| Simulating Quantum Hamiltonian Dynamics | Q064、Q071、X18 |
| Preparing Eigenstates and Thermal States | Q072、Q103、X05、X19、X42 |
| Knot Invariants | Q065、X17 |
| Three-manifold Invariants | Q066 |
| Partition Functions | Q067 |
| Zeta Functions | Q011 |
| Weight Enumerators | Q068 |
| Simulated Annealing | Q082、X34 |
| String Rewriting | Q069 |
| Matrix Powers | Q070 |
| Probabilistic Sampling | Q076、Q077、Q078、Q079、Q080、Q081 |
| Polynomial Quantum Speedups for Constraint Satisfaction Problems | Q083、Q087 |
| Adiabatic Algorithms | Q086、X32 |
| Quantum Approximate Optimization | Q087、Q086 |
| Gradient Estimation and Learning Polynomials | Q062、Q041 |
| Semidefinite Programming | Q058、Q094 |
| Convex Optimization | Q057 |
| Optimization by Decoded Quantum Interferometry | Q088 |
| Linear Systems | Q059、Q096 |
| Estimating Determinants and Other Spectral Sums | Q098、X16 |
| Machine Learning | Q089、Q090、Q091、Q092、Q093、Q095、Q099、Q101、X27、X30 |
| Tensor Principal Component Analysis and Planted Inference | Q100 |
| Solving Linear Differential Equations | Q097 |
| Solving Nonlinear Differential Equations | X23 |
| Quantum Dynamic Programming for path-in-the-hypercube | Q085 |
| Computing the Principal Eigenvector | Q060 |
| Approximating Nash Equilibria | Q061 |
| Lattice Problems by Filtering | Q016、Q017、X31 |
| Double-bracket quantum algorithms | Q102 |

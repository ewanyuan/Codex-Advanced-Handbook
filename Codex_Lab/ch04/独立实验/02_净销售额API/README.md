# 4.2.2–4.2.3 净销售额工具实验
先运行 python api_experiment.py 验证通用工具、专用工具、负净额和非法参数。离线结果只验证执行层，并非模型选择证据。再执行 python compare_departments.py 验证20部门中严格大于10%的五条异常。CH04-005 使用 compare_modes.py --live 完成三组真实模型对照，自动记录调用、覆盖、结果、耗时和实际 Token；不把本地计算耗时当模型成本。默认不加 --live 为离线协议测试。
真实模型API实验可选：先按 Codex_Lab/README.md 运行 configure_api.py 完成本机配置（可能计费）；分别执行 python api_experiment.py --live --variant A --repeat 3 --out A.json；将A替换为B、C、shell并更换输出文件名。每个任务从独立输入开始。核对 tasks.json 对应验收口径，记录工具选择、实际参数、返回结果、错误调用、最终答复；本包不预先填写模型成绩。

## V1.2补充
本书新增 CH04-005、007、013、014 四项完整配套；从 Codex_Lab 根目录执行 python lab04.py --help，按根目录《第四章四项补充实验.md》操作。05的离线测试不代表模型对照；14/15真实CLI需已登录并支持相应模式。

# 配套程序离线验收
在Codex_Lab根目录运行 python verification/test_four_labs.py。verify_all.py 另需 lxml（仅测试脚本，不是参考应用运行依赖）。verify_launcher.py 为Linux本地启动测试，自动创建临时副本并显式使用 --offline，不修改读者的模拟数据库。验证记录为本轮实际离线测试，不代表在线Codex/API或其他操作系统实测。

在根目录运行 python verification/test_api_config.py，测试模型列表、工具调用协议、配置存储/恢复、独立进程读取及阶段应用。测试使用假凭据和本地协议夹具，不代表真实OpenAI模型或原生系统凭据管理器已实测。

V1.29.3新增真实本地HTTP 429响应测试，覆盖余额、计费/额度、组织/项目/密钥支出、速率、无法识别的错误，以及配置程序停止且不覆盖原配置。此测试不消耗在线API额度。

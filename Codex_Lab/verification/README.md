# 配套案例怎么验收

从 `Codex_Lab` 目录运行下面的命令。Python 3.10 以上可用。没有 API 密钥也能完成下表的检查。

| 命令 | 检查内容 |
|---|---|
| `python verification/verify_book.py` | 只读核对 10 章入口、20 条顾客留言、订单快照、案例文件、附录 A 的 20 个资源方向与本地链接 |
| `python verification/test_four_labs.py` | 第四章工具调用、样本、Skill 触发任务和本机教学页面 |
| `python -m unittest -v test_lab test_readtools test_replan` | 从本目录运行第八章参考程序的三组单元测试，和进入 `ch08/checkpoint` 执行相同命令使用同一份测试代码 |
| `python verification/verify_ch09_ch10.py` | 用临时数据库和本机 HTTP 服务验证 B001、S01 发布、只读巡检、提取双库、原应用回归、售前复用、S02 预演与发布、访问限制和重启 |
| `python verification/verify_launcher.py` | 在临时副本检查第六至十章统一启动器和两个本地入口 |
| `python verification/test_api_config.py` | 只用本地模拟服务、假凭据和临时文件验证配置、工具调用、分阶段启动及 429 错误处理 |

第九、十章联合验收不会替你填写自己的数据库。若要复核自己做出的第十章成果，请按[手册](../操作手册.md)核对实际业务库和知识库路径，在发布前用 `rehearse.py` 预演。若只想观察一次正常示范，可以直接运行联合验收命令。

## 运行各章测试与网页流程

```shell
python -m pip install lxml
python verification/verify_all.py
```

只有这项网页自动化检查需要 lxml。它会在临时库依次验证第六至十章的网页，用本机回环端口，在本目录写入单元测试文本、页面快照和 `验证结果.json`。请勿用 Python 的 `-O` 选项跳过断言。

## 真实模型验证

`python verification/verify_live.py 5` 会读取你按[附录 D](../../resources/appendix-d-lab-index.md)配置的本机凭据并产生真实 API 请求，可能收费。参数可换成 6、7、8、9、10。离线测试只覆盖确定性业务规则和模拟调用，模型回答是否准确仍要在实际使用中复核。

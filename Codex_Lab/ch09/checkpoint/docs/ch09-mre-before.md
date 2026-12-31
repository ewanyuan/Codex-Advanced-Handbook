# L001 响应丢失复现

在第八章独立参考副本的 `checkpoint` 中执行 `python -m unittest -v test_lab.LabTests.test_06_baseline_duplicate`。当模拟业务台已受理而调用方未收到回执时，首次受理为 1 条。旧版原号重试会再新增 1 条，最终为 2 条。

切换到第九章参考程序后，以同样的故障条件执行 `python -m unittest -v test_regression.Regression.test_R03`。本轮实测响应丢失为 1→1，请求未达为 0→1，正常重复提交为 1→1，同号改数量返回 422 并记录审计。实验只用临时库，未接入实际业务服务。

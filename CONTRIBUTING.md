# Contributing

欢迎提交通用化改进、测试、文档和新模型适配。

提交前请：

1. 使用虚构或脱敏数据；
2. 运行 `python scripts/prepublish_check.py`；
3. 运行 `python -m unittest discover -s tests -v`；
4. 不要把某一家组织的名称、编号格式或业务分类写死在核心代码中；
5. 新增模型必须通过配置注入，并提供无网络单元测试。

建议从 Issue 开始讨论较大的行为变化。Pull Request 应聚焦一个主题，并说明
使用场景、实现方案与验证方法。提交即表示你同意按本项目 MIT License 授权
你的贡献。

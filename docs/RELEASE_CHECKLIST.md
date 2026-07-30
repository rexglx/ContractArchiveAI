# Release checklist

## 本地验证

- [ ] 使用受支持的最低 Python 版本安装依赖；
- [ ] 运行 `python scripts/prepublish_check.py`；
- [ ] 运行 `python scripts/diagnose_paths.py`；
- [ ] 运行 `python -m unittest discover -s tests -v`；
- [ ] 用完全虚构的 PDF 完成一次画像学习与日常归档；
- [ ] 确认 Git 状态中没有 `.env`、PDF、画像、日志或审计记录；
- [ ] 确认 README、版本号和 CHANGELOG 一致。

## GitHub 设置

- [ ] 启用 Secret scanning 与 Push protection；
- [ ] 启用 Private vulnerability reporting；
- [ ] 保护默认分支并要求 CI 通过；
- [ ] 检查 Issue 与 Pull Request 模板；
- [ ] 创建 `v0.2.0` 标签和 Release，并附上 CHANGELOG 摘要。

## 合规确认

- [ ] 已获得公开相关代码所需的内部授权；
- [ ] 不包含雇主或客户专有代码、数据与分类规则；
- [ ] 截图、示例画像和演示文件均为虚构或已获授权；
- [ ] 已确认第三方 API、SDK 和模型服务条款适合目标用途。

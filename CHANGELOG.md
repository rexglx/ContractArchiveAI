# Changelog

本项目遵循 [Semantic Versioning](https://semver.org/)。

## [0.2.0] - 2026-07-30

### Added

- 新增 `scripts/diagnose_paths.py` 离线部署诊断脚本；
- 新增 `start_windows.bat` 和 `start_unix.sh` 启动脚本（含依赖诊断）；
- 通过 `pip install .` 安装后提供 `contract-archive-ai` 命令行入口；
- 新增目录回退与跨平台部署单元测试。

### Fixed

- 首次克隆时自动创建被 `.gitignore` 排除的运行目录；
- 移除对开发机当前目录的隐式依赖；
- 程序目录不可写时自动回退到跨平台用户数据目录；
- 增加 `CONTRACT_ARCHIVE_HOME` 自定义工作目录环境变量；
- GUI 启动异常时显示友好错误提示。

## [0.1.0] - 2026-07-30

### Added

- 从代表性 PDF 学习可审核的组织分类画像；
- 使用 GLM-OCR 与可配置 DeepSeek 模型进行日常分类；
- 按画像生成文件名和分类目录；
- SHA-256 内容去重、断点续跑与 JSONL 审计记录；
- 身份证号、银行卡号、手机号和邮箱的基础掩码；
- Tkinter 图形界面、离线核心测试与发布前安全扫描。

# ContractArchiveAI

面向组织的自适应文档分类与归档工具。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

> 当前版本：`v0.2.0`。项目处于早期公开测试阶段，请先用虚构或脱敏文件验证效果。

它不是把某一家公司的分类规则写死在代码中，而是先从使用方提供的
50–100 份代表性文档中学习本组织的分类体系、字段、命名规则和主体角色，
生成一个可人工审核的 `organization_profile.json`，再使用低成本快速模型
执行日常批量归档。

English version: [en/README.md](en/README.md)

## 工作方式

### 阶段 A：组织样本学习

1. 使用方准备 50–100 份已经具有代表性的 PDF；
2. GLM-OCR 提取文本；
3. `deepseek-v4-pro` 分批归纳分类、字段、编号和命名特征；
4. 高能力模型再合并各批次报告；
5. 生成组织画像、分类体系和生产提示词；
6. 使用方在正式运行前审核并按需修改 JSON。

样本不会被提交到本仓库。生成的画像默认也被 `.gitignore` 排除。

### 阶段 B：日常生产

1. GLM-OCR 提取单份文件文本；
2. `deepseek-v4-flash` 按组织画像分类并提取字段；
3. 规则引擎生成文件名、分类归档、内容去重和审计记录；
4. 已处理文件自动跳过，失败文件集中进入复盘目录。

## 快速开始

```powershell
git clone https://github.com/rexglx/ContractArchiveAI.git
cd ContractArchiveAI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/diagnose_paths.py
python app.py
```

需要 Python 3.10 或更高版本。密钥可以在 GUI 中临时输入，也可以设置
`ZHIPU_API_KEY` 和 `DEEPSEEK_API_KEY` 环境变量。本项目不会自动读取 `.env`
文件；`.env.example` 仅用于说明可用变量。

### 默认目录与跨电脑部署

首次启动时程序会自动创建以下目录，因此刚克隆的仓库不需要手工新建空文件夹：

```text
samples/    组织学习样本
profiles/   生成的组织画像
input/      日常待处理 PDF
output/     归档结果与审计日志
```

目录选择顺序如下：

1. 如果设置了 `CONTRACT_ARCHIVE_HOME`，使用该目录；
2. 否则优先使用源码仓库或 EXE 所在目录；
3. 如果该位置不可写，自动回退到用户数据目录：
   - Windows：`%LOCALAPPDATA%\ContractArchiveAI`
   - macOS：`~/Library/Application Support/ContractArchiveAI`
   - Linux：`$XDG_DATA_HOME/contract-archive-ai` 或
     `~/.local/share/contract-archive-ai`

Windows 用户完成虚拟环境和依赖安装后，也可以双击 `start_windows.bat`；
Linux/macOS 用户可以运行 `sh start_unix.sh`。两个启动脚本都会先执行离线目录与
依赖诊断。

也支持作为本地 Python 包安装：

```powershell
python -m pip install .
contract-archive-ai
```

通过包管理器安装时，源码/安装目录通常不可写，程序会自动使用上述用户数据目录。

启动后：

1. 在"样本学习"中选择代表性 PDF，生成组织画像；
2. 人工检查并修订生成的画像 JSON；
3. 在"日常归档"中选择输入、输出目录和画像文件后开始处理。

程序默认复制源文件，不修改原始 PDF。归档结果包含分类目录、失败件目录与
`records.jsonl` 审计记录。

## 隐私与安全

- 不要提交真实合同、OCR 文本、API Key 或组织画像；
- 样本学习前会掩码身份证号、银行卡号、手机号和电子邮箱；
- 公司名称和业务术语默认保留，因为它们是学习主体角色和分类的重要特征；
- 应确认使用第三方模型处理文档符合本组织的数据出境、保密和供应商政策；
- 本项目不是法律意见或档案合规认证工具，重要档案应保留人工复核。

## 项目结构

```text
app.py                         图形界面
start_windows.bat              Windows 诊断并启动
start_unix.sh                  Linux/macOS 诊断并启动
adaptive_archive/
  config.py                    模型和运行配置
  clients.py                   OCR、模型调用和重试
  privacy.py                   敏感字段掩码
  profile.py                   组织画像与生产提示词
  learning.py                  样本学习
  production.py                分类、命名、归档、去重、续跑
profiles/example_profile.json  可公开的虚构示例
tests/                         不联网单元测试
scripts/diagnose_paths.py      目录和依赖诊断
```

## 模型配置

默认使用：

- 样本学习：`deepseek-v4-pro`
- 日常生产：`deepseek-v4-flash`
- OCR：`glm-ocr`

所有模型名均可通过环境变量或 GUI 修改，避免模型升级时修改业务代码。

## 已知限制

- 当前仅处理输入目录顶层的 PDF；
- OCR 与分类需要访问第三方云服务，会产生相应费用；
- 脱敏为规则匹配，不能保证识别所有敏感信息；
- 自动分类可能出错，重要合同与档案必须人工复核；
- 尚未提供本地 OCR、私有模型与命令行接口。
## 贡献者

感谢以下贡献者参与项目开发与完善：

- [rexglx](https://github.com/rexglx) — Project Maintainer
- [Tartineak](https://github.com/Tartineak) — Contributor
## 开发与测试

运行：

```powershell
python scripts/prepublish_check.py
python scripts/diagnose_paths.py
python -m unittest discover -s tests -v
```

架构说明见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)，贡献方式见
[CONTRIBUTING.md](CONTRIBUTING.md)，安全问题请阅读 [SECURITY.md](SECURITY.md)。

## 许可证

本项目使用 [MIT License](LICENSE)。第三方 API、SDK 和模型服务受各自条款约束。

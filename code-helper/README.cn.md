# Code Helper 插件

一个为 Claude Code 提供 Codex CLI 集成的代码审核插件。

## 功能特性

- **自动化代码审核**：利用 Codex CLI 进行全面的代码分析
- **智能集成**：根据代码量和 Git 状态自动选择最佳审核方式
- **会话持续性**：在多轮审核中保持上下文连贯
- **结果验证**：对 Codex 的建议进行二次核查，识别可能的误判

## 安装

### 前置要求

安装此插件前，请确保已安装：
- Claude Code
- Codex CLI（已添加到 PATH 环境变量）
- Python 3.7+

### 从 GitHub 安装

```shell
# 添加 marketplace
/plugin marketplace add github:breakstring/claude-code-marketplace

# 安装插件
/plugin install code-helper@claude-code-marketplace
```

**安装完成后，请重启 Claude Code 以激活插件。**

### 从本地安装（用于开发测试）

```shell
# 克隆仓库
git clone https://github.com/breakstring/claude-code-marketplace.git

# 添加本地 marketplace
/plugin marketplace add ./claude-code-marketplace

# 安装插件
/plugin install code-helper@claude-code-marketplace
```

## 使用方法

安装完成后，`codex-code-reviewer` 技能将自动可用。只需向 Claude 提出代码审核请求：

- "审查这个文件的代码质量"
- "检查我最近的改动是否有潜在问题"
- "分析这段认证代码的安全性"
- "审查这些数据库查询的性能影响"

Claude 会自动调用 Codex CLI 集成，并根据代码变更情况选择合适的审核方式。

## 包含的技能

### codex-code-reviewer

使用 Codex CLI 进行智能化代码审核：

**核心特性：**
- **智能代码提交**：根据代码量和 Git 状态自动选择审核方式
- **会话管理**：在相关审核请求之间保持上下文
- **验证工作流**：根据项目上下文验证 Codex 的建议

**审核方式：**
- 直接代码提交（适用于 < 100 行的变更）
- 基于 Git 的分析（适用于大规模变更且 Git 状态清晰）
- 文件列表审核（适用于特定文件组）

**使用场景：**
- 新功能完成后的代码质量检查
- Bug 修复后的验证
- 重构代码的正确性审核
- 安全漏洞评估
- 代码合并前的审查

## 配置

无需额外配置。该技能使用您现有的 Codex CLI 安装，并自动确定最优的审核方式。

## 故障排查

**找不到 Codex CLI：**
- 验证安装：`which codex`（Linux/Mac）或 `where codex`（Windows）
- 确保 Codex CLI 已添加到 PATH 环境变量

**权限错误：**
- 检查 Claude Code 是否有项目文件的读取权限
- 验证 Python 脚本可执行：`chmod +x code-helper/skills/codex-reviewer/scripts/codex-reviewer.py`

**插件未显示：**
- 完全重启 Claude Code
- 验证安装：`/plugin` → "管理插件"

**审核超时：**
- 默认超时时间为 2 小时（7200000 毫秒）
- 如需调整可设置 `CODEX_TIMEOUT` 环境变量

## 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 支持

- **问题反馈**：[GitHub Issues](https://github.com/breakstring/claude-code-marketplace/issues)
- **项目仓库**：[github:breakstring/claude-code-marketplace](https://github.com/breakstring/claude-code-marketplace)

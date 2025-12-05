# Code Helper Plugin

A Claude Code plugin that provides integrated code review capabilities using Codex CLI.

## Features

- **Automated Code Review**: Leverage Codex CLI for comprehensive code analysis
- **Smart Integration**: Intelligently choose between direct code submission and Git-based analysis
- **Session Continuity**: Maintain context across multiple review iterations
- **Result Verification**: Secondary validation of Codex suggestions to identify potential false positives

## Installation

### Prerequisites

Before installing this plugin, ensure you have:
- Claude Code installed
- Codex CLI installed and available in your PATH
- Python 3.7+

### Install from GitHub

```shell
# Add the marketplace
/plugin marketplace add github:breakstring/claude-code-marketplace

# Install the plugin
/plugin install code-helper@claude-code-marketplace
```

**After installation, restart Claude Code to activate the plugin.**

### Install from Local Clone (for development)

```shell
# Clone the repository
git clone https://github.com/breakstring/claude-code-marketplace.git

# Add the local marketplace
/plugin marketplace add ./claude-code-marketplace

# Install the plugin
/plugin install code-helper@claude-code-marketplace
```

## Usage

Once installed, the `codex-code-reviewer` skill is automatically available. Simply ask Claude to review your code:

- "Review this file for code quality issues"
- "Check my recent changes for potential bugs"
- "Analyze the security of this authentication code"
- "Review the performance implications of these database queries"

Claude will automatically invoke the Codex CLI integration and choose the appropriate review method based on your code changes.

## Skills Included

### codex-code-reviewer

Performs automated code review using Codex CLI with intelligent context management:

**Key Features:**
- **Smart Code Submission**: Automatically decides between direct code submission and Git-based analysis
- **Session Management**: Maintains context across related review requests
- **Verification Workflow**: Validates Codex suggestions against project context

**Review Methods:**
- Direct code submission (for changes < 100 lines)
- Git-based analysis (for larger changesets with clean Git state)
- File list review (for specific file groups)

**Use Cases:**
- Code quality checks after implementing new features
- Bug fix verification
- Refactoring validation
- Security vulnerability assessment
- Pre-merge code review

## Configuration

No additional configuration required. The skill uses your existing Codex CLI installation and automatically determines the optimal review approach.

## Troubleshooting

**Codex CLI not found:**
- Verify installation: `which codex` (Linux/Mac) or `where codex` (Windows)
- Ensure Codex CLI is in your PATH

**Permission errors:**
- Check Claude Code has read access to project files
- Verify Python script is executable: `chmod +x code-helper/skills/codex-reviewer/scripts/codex-reviewer.py`

**Plugin not appearing:**
- Restart Claude Code completely
- Verify installation: `/plugin` → "Manage Plugins"

**Review timeout:**
- Default timeout is 2 hours (7200000ms)
- Set `CODEX_TIMEOUT` environment variable if needed

## License

MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/breakstring/claude-code-marketplace/issues)
- **Repository**: [github:breakstring/claude-code-marketplace](https://github.com/breakstring/claude-code-marketplace)

#!/usr/bin/env python3
# /// script
# requires-python = ">=3.8"
# dependencies = []
# ///
"""
代码参考自：https://github.com/cexll/myclaude/blob/master/skills/codex/SKILL.md
Codex CLI wrapper for code review (read-only mode).

Usage:
    New session:  ./codex-reviewer.py "task" [workdir]
    Stdin mode:   ./codex-reviewer.py - [workdir] < prompt.txt
    Resume:       ./codex-reviewer.py resume <session_id> "task" [workdir]

Environment:
    CODEX_TIMEOUT: Timeout in seconds (default: 7200 = 2 hours)
"""
import subprocess
import json
import sys
import os
from typing import Optional, Tuple

DEFAULT_WORKDIR = '.'
DEFAULT_TIMEOUT = 7200
FORCE_KILL_DELAY = 5


def log_error(message: str):
    sys.stderr.write(f"ERROR: {message}\n")
    sys.stderr.flush()


def log_status(message: str):
    sys.stderr.write(f"[codex] {message}\n")
    sys.stderr.flush()


def resolve_timeout() -> int:
    raw = os.environ.get('CODEX_TIMEOUT', '')
    if not raw:
        return DEFAULT_TIMEOUT
    try:
        parsed = int(raw)
        if parsed <= 0:
            return DEFAULT_TIMEOUT
        return parsed // 1000 if parsed > 10000 else parsed
    except ValueError:
        return DEFAULT_TIMEOUT


def normalize_text(text) -> Optional[str]:
    if isinstance(text, str):
        return text
    if isinstance(text, list):
        return ''.join(text)
    return None


def parse_args() -> dict:
    if len(sys.argv) < 2:
        log_error('Task required')
        log_error('Usage: codex-reviewer.py "task" [workdir]')
        log_error('       codex-reviewer.py - [workdir] < prompt.txt')
        log_error('       codex-reviewer.py resume <session_id> "task" [workdir]')
        sys.exit(1)

    if sys.argv[1] == 'resume':
        if len(sys.argv) < 4:
            log_error('Resume mode requires: resume <session_id> <task>')
            sys.exit(1)
        task_arg = sys.argv[3]
        return {
            'mode': 'resume',
            'session_id': sys.argv[2],
            'task': task_arg,
            'explicit_stdin': task_arg == '-',
            'workdir': sys.argv[4] if len(sys.argv) > 4 else DEFAULT_WORKDIR,
        }

    task_arg = sys.argv[1]
    return {
        'mode': 'new',
        'task': task_arg,
        'explicit_stdin': task_arg == '-',
        'workdir': sys.argv[2] if len(sys.argv) > 2 else DEFAULT_WORKDIR,
    }


def should_use_stdin(task_text: str, from_pipe: bool) -> bool:
    if from_pipe:
        return True
    if '\n' in task_text or '\\' in task_text:
        return True
    return len(task_text) > 800


def build_codex_args(params: dict, target_arg: str) -> list:
    if params['mode'] == 'resume':
        return [
            'codex', 'exec',
            '--skip-git-repo-check',
            '--json',
            'resume',
            params['session_id'],
            target_arg
        ]
    return [
        'codex', 'exec',
        '--skip-git-repo-check',
        '-C', params['workdir'],
        '--json',
        target_arg
    ]


def run_codex_process(
    codex_args: list, 
    task_text: str, 
    use_stdin: bool, 
    timeout_sec: int
) -> Tuple[str, Optional[str]]:
    thread_id: Optional[str] = None
    last_agent_message: Optional[str] = None
    process: Optional[subprocess.Popen] = None
    command_count = 0
    reasoning_count = 0

    try:
        log_status("启动审核...")
        
        process = subprocess.Popen(
            codex_args,
            stdin=subprocess.PIPE if use_stdin else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )

        if use_stdin and process.stdin is not None:
            process.stdin.write(task_text)
            process.stdin.flush()
            process.stdin.close()

        if process.stdout is None:
            log_error('Stdout pipe not available')
            sys.exit(1)

        for line in process.stdout:
            line = line.strip()
            if not line:
                continue

            try:
                event = json.loads(line)
                event_type = event.get('type', '')
                
                if event_type == 'thread.started':
                    thread_id = event.get('thread_id')
                
                elif event_type == 'item.completed':
                    item = event.get('item', {})
                    item_type = item.get('type', '')
                    
                    if item_type == 'reasoning':
                        reasoning_count += 1
                    elif item_type == 'command_execution':
                        command_count += 1
                    elif item_type == 'agent_message':
                        text = normalize_text(item.get('text'))
                        if text:
                            last_agent_message = text
                
                elif event_type == 'turn.completed':
                    usage = event.get('usage', {})
                    log_status(f"完成: {command_count}命令, {reasoning_count}推理, tokens({usage.get('input_tokens', 0)}/{usage.get('output_tokens', 0)})")

            except json.JSONDecodeError:
                pass

        returncode = process.wait(timeout=timeout_sec)
        
        if returncode != 0:
            log_error(f'Codex exited with status {returncode}')
            sys.exit(returncode)

        if not last_agent_message:
            log_error('No agent_message in output')
            sys.exit(1)

        return last_agent_message, thread_id

    except subprocess.TimeoutExpired:
        log_error('Execution timeout')
        if process:
            process.kill()
            try:
                process.wait(timeout=FORCE_KILL_DELAY)
            except subprocess.TimeoutExpired:
                pass
        sys.exit(124)

    except FileNotFoundError:
        log_error("'codex' command not found in PATH")
        sys.exit(127)

    except KeyboardInterrupt:
        log_error("Interrupted")
        if process:
            process.terminate()
            try:
                process.wait(timeout=FORCE_KILL_DELAY)
            except subprocess.TimeoutExpired:
                process.kill()
        sys.exit(130)


def main():
    params = parse_args()
    timeout_sec = resolve_timeout()
    explicit_stdin = params.get('explicit_stdin', False)

    if explicit_stdin:
        task_text = sys.stdin.read()
        if not task_text.strip():
            log_error("Stdin mode requires input from stdin")
            sys.exit(1)
        from_pipe = True
    elif not sys.stdin.isatty():
        piped = sys.stdin.read()
        if piped.strip():
            task_text = piped
            from_pipe = True
        else:
            task_text = params['task']
            from_pipe = False
    else:
        task_text = params['task']
        from_pipe = False

    use_stdin = should_use_stdin(task_text, from_pipe)
    target_arg = '-' if use_stdin else task_text
    codex_args = build_codex_args(params, target_arg)

    agent_message, thread_id = run_codex_process(
        codex_args, task_text, use_stdin, timeout_sec
    )

    sys.stdout.write(f"{agent_message}\n")
    if thread_id:
        sys.stdout.write(f"\n---\nSESSION_ID: {thread_id}\n")
    sys.stdout.flush()


if __name__ == '__main__':
    main()


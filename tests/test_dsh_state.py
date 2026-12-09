"""Regression test for DSH recovery from a lost legacy board binding."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "portable-swarm" / "scripts" / "swarm_board.py"
ADAPTER = ROOT / "adapters" / "dsh" / "index.mjs"


@unittest.skipUnless(shutil.which("node"), "DSH adapter regression requires Node.js")
class DshStaleStateTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="portable-swarm-dsh-state-")
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.dsh_home = root / "dsh-home"
        self.state_home = root / "state-home"
        self.dsh_home.mkdir(mode=0o700)
        self.state_home.mkdir(mode=0o700)
        self.environment = {
            **os.environ,
            "DSH_HOME": str(self.dsh_home),
            "SWARM_STATE_HOME": str(self.state_home),
        }

    def board_path(self, chat_id):
        result = subprocess.run(
            [sys.executable, str(CLI), "path", "--host", "dsh", "--chat", chat_id],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        return Path(result.stdout.strip())

    def test_status_and_off_report_missing_board_without_creation_then_on_recovers(self):
        root_id = "stale-chat-root"
        persistent_board = self.board_path(root_id)
        missing_legacy_board = Path(self.temporary.name) / "old-state" / "missing.sqlite3"
        self.assertFalse(persistent_board.exists())
        self.assertFalse(missing_legacy_board.exists())

        module_url = json.dumps(ADAPTER.as_uri())
        script = f"""
import {{ createHash }} from 'node:crypto'
import {{ access, mkdir, writeFile }} from 'node:fs/promises'
import {{ join }} from 'node:path'
const {{ apply }} = await import({module_url})
const rootId = {json.dumps(root_id)}
const stateRoot = join(process.env.DSH_HOME, 'portable-swarm')
await mkdir(stateRoot, {{ recursive: true, mode: 0o700 }})
const stateId = createHash('sha256').update(rootId).digest('hex')
const bindingPath = join(stateRoot, `${{stateId}}.json`)
await writeFile(bindingPath, JSON.stringify({{ board: {json.dumps(str(missing_legacy_board))} }}), {{ mode: 0o600 }})
const commands = {{}}
const ctx = {{
  inject(_features, install) {{ install({{ commands: {{ register(command) {{ commands[command.name] = command }} }} }}) }},
  on() {{}},
  agents: {{ get() {{ return undefined }} }},
  subagents: {{ async listChildren() {{ return [] }} }},
}}
apply(ctx)
const agent = {{ id: rootId, session: {{ header: {{ parentSession: null }} }} }}
const signal = {{ throwIfAborted() {{}} }}
async function command(rawInput) {{
  return commands.swarm.handler({{ agent, rawInput, signal }})
}}
const before = await command('status')
const off = await command('off')
let boardExistsAfterOff = true
try {{ await access({json.dumps(str(persistent_board))}) }}
catch (error) {{ if (error.code === 'ENOENT') boardExistsAfterOff = false; else throw error }}
const after = await command('on')
const recovered = await command('status')
console.log(JSON.stringify({{ before, off, after, recovered, boardExistsAfterOff }}))
"""
        result = subprocess.run(
            [shutil.which("node"), "--input-type=module", "-e", script],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=45,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        outcomes = json.loads(result.stdout)

        self.assertEqual(outcomes["before"]["kind"], "success")
        self.assertIn("swarm=off", outcomes["before"]["text"])
        self.assertIn("旧任务板已丢失", outcomes["before"]["text"])
        self.assertEqual(outcomes["off"]["kind"], "success")
        self.assertFalse(outcomes["boardExistsAfterOff"], "status/off must not create a replacement board")

        self.assertEqual(outcomes["after"]["kind"], "success")
        self.assertIn("swarm=on", outcomes["after"]["text"])
        self.assertTrue(persistent_board.is_file())
        self.assertIn("swarm=on", outcomes["recovered"]["text"])
        events = subprocess.run(
            [sys.executable, str(CLI), "read", persistent_board],
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(events.returncode, 0, events.stderr.strip())
        mode_events = [json.loads(line) for line in events.stdout.splitlines()]
        self.assertEqual([event["text"] for event in mode_events], ["swarm=on"])


if __name__ == "__main__":
    unittest.main()

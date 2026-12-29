"""Minimal stdio client for pcbcraft-cli's MCP server."""
import json, os, subprocess
from pathlib import Path

CLI = os.environ.get('PCBCRAFT_CLI', str(Path.home()/'pcbcraft/target/debug/pcbcraft-cli'))


class Pcb:
    def __init__(self):
        self.p = subprocess.Popen([CLI, 'mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.n = 0
        self._rpc('initialize', protocolVersion='2025-11-25', capabilities={}, clientInfo=dict(name='build', version='1'))
        self._send(dict(jsonrpc='2.0', method='notifications/initialized'))

    def _send(self, m):
        self.p.stdin.write(json.dumps(m) + '\n')
        self.p.stdin.flush()

    def _rpc(self, method, **params):
        self.n += 1
        self._send(dict(jsonrpc='2.0', id=self.n, method=method, params=params))
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError('pcbcraft-cli stopped')
            m = json.loads(line)
            if m.get('id') == self.n:
                if 'error' in m:
                    raise RuntimeError(m['error'])
                return m['result']

    def tool(self, name, **args):
        r = self._rpc('tools/call', name=name, arguments=args)
        text = next((c['text'] for c in r['content'] if c['type'] == 'text'), '{}')
        if r.get('isError'):
            raise RuntimeError(f'{name} {json.dumps(args)[:300]}: {text[:1200]}')
        try:
            return json.loads(text)
        except ValueError:
            return text

    def do(self, command, **params):
        return self.tool('execute', command=command, params=params)

    def project(self):
        return self.tool('inspect_design')['project']

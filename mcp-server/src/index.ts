#!/usr/bin/env node
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

// node:sqlite prints an ExperimentalWarning on first use; keep stderr quiet for MCP hosts.
const emit = process.emitWarning.bind(process);
process.emitWarning = ((warning: string | Error, ...rest: unknown[]) => {
  const text = typeof warning === 'string' ? warning : warning.message;
  if (text.includes('SQLite is an experimental feature')) return;
  (emit as (...a: unknown[]) => void)(warning, ...rest);
}) as typeof process.emitWarning;

const { createServer, SERVER_NAME, SERVER_VERSION } = await import('./server.js');

if (process.argv.includes('--version')) {
  console.log(SERVER_VERSION);
  process.exit(0);
}

try {
  const server = createServer();
  await server.connect(new StdioServerTransport());
  console.error(`${SERVER_NAME} MCP server ${SERVER_VERSION} running on stdio`);
} catch (err) {
  console.error(`Failed to start ${SERVER_NAME}: ${(err as Error).message}`);
  process.exit(1);
}

// Only the main session starts the research agent. A subagent's calls carry an agentId.
export function register(on) {
  on('tool.call', { tool: 'Agent' }, ($, e, next) =>
    e.agentId && e.subagent_type === 'parallel-kit:research-agent'
      ? { deny: 'Only the main session starts the research agent. Report the question to whoever started you.' }
      : next(e),
  )
}

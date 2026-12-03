// Plugin de OpenCode V2: registra llamadas a herramientas en .ai-logs/ con el mismo esquema
// (ai-usage-event/v1) que los hooks de Claude Code y Copilot CLI.
//
// API usada (documentada en https://opencode.ai/docs/build/plugins/server/):
//   ctx.tool.hook("execute.before" | "execute.after", handler)
// Campos del evento (tool, sessionID, agent, status, error) verificados contra los tipos de @opencode/plugin 2.4.4.
// La guardia de seguridad NO va aquí: está declarada en `permissions` de opencode.json (nativo).
// Si usas OpenCode V1, borra este archivo y usa extras/opencode-v1/ai-usage.ts.
import { Plugin } from "@opencode/plugin"
import { appendFileSync, mkdirSync } from "node:fs"
import { join, basename } from "node:path"

const SHELL = new Set(["bash", "shell"])

function write(root: string, rec: Record<string, unknown>) {
  if (process.env.AI_LOG_DISABLED === "1") return
  try {
    const dir = process.env.AI_LOG_DIR ?? join(root, ".ai-logs")
    mkdirSync(dir, { recursive: true })
    const ts = new Date().toISOString()
    const clean = Object.fromEntries(Object.entries({ schema: "ai-usage-event/v1", ts, tool: "opencode", repo: basename(root), ...rec })
      .filter(([, v]) => v !== undefined && v !== null))
    appendFileSync(join(dir, `events-${ts.slice(0, 7)}.jsonl`), JSON.stringify(clean) + "\n")
  } catch {
    // registrar nunca debe interrumpir la sesión
  }
}

function shellProgram(tool: string, input: unknown): string | undefined {
  if (!SHELL.has(String(tool).toLowerCase())) return undefined
  const raw = (input as { command?: unknown } | null)?.command
  const cmd = typeof raw === "string" ? raw : undefined
  if (!cmd) return undefined
  return process.env.AI_LOG_DETAILS === "1" ? cmd : cmd.trim().split(/\s+/)[0]
}

export default Plugin.define({
  id: "ai-sdlc.usage",
  async setup(ctx) {
    const root: string = (ctx.location as { project?: { canonical?: string } })?.project?.canonical ?? process.cwd()

    await ctx.tool.hook("execute.before", (event) => {
      write(root, { event: "pre_tool", session_id: event.sessionID, agent_type: event.agent, tool_name: event.tool, shell_cmd: shellProgram(event.tool, event.input) })
    })

    await ctx.tool.hook("execute.after", (event) => {
      const failed = event.status === "error"
      const detail = failed && process.env.AI_LOG_DETAILS === "1" ? String((event.error as { message?: unknown })?.message ?? "").slice(0, 300) : true
      write(root, {
        event: failed ? "tool_failure" : "post_tool",
        session_id: event.sessionID,
        agent_type: event.agent,
        tool_name: event.tool,
        status: event.status,
        error: failed ? detail : undefined,
      })
    })
  },
})

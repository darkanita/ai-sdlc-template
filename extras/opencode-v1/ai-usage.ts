// Variante para OpenCode V1 (API @opencode-ai/plugin). Cópiala a .opencode/plugins/ai-usage.ts
// SOLO si usas V1: los plugins V1 no se ejecutan en V2 y viceversa.
// tool.execute.before/after verificados contra los tipos de @opencode-ai/plugin 1.19.6.
// ⚠ La ruta del sessionID dentro de los eventos session.* no está tipada; se lee de forma defensiva.
import type { Plugin } from "@opencode-ai/plugin"
import { appendFileSync, mkdirSync } from "node:fs"
import { join, basename } from "node:path"

export const AiUsagePlugin: Plugin = async ({ directory }) => {
  const write = (rec: Record<string, unknown>) => {
    if (process.env.AI_LOG_DISABLED === "1") return
    try {
      const dir = process.env.AI_LOG_DIR ?? join(directory, ".ai-logs")
      mkdirSync(dir, { recursive: true })
      const ts = new Date().toISOString()
      const clean = Object.fromEntries(Object.entries({ schema: "ai-usage-event/v1", ts, tool: "opencode", repo: basename(directory), ...rec })
        .filter(([, v]) => v !== undefined && v !== null))
      appendFileSync(join(dir, `events-${ts.slice(0, 7)}.jsonl`), JSON.stringify(clean) + "\n")
    } catch {}
  }
  return {
    "tool.execute.before": async (input: any) => {
      write({ event: "pre_tool", session_id: input?.sessionID, tool_name: input?.tool })
    },
    "tool.execute.after": async (input: any) => {
      write({ event: "post_tool", session_id: input?.sessionID, tool_name: input?.tool })
    },
    event: async ({ event }: any) => {
      const map: Record<string, string> = { "session.created": "session_start", "session.idle": "stop", "session.error": "tool_failure" }
      if (map[event?.type]) write({ event: map[event.type], session_id: event?.properties?.sessionID ?? event?.properties?.info?.id })
    },
  }
}

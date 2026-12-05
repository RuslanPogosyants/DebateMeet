import { spawnSync } from "node:child_process";
import { Plugin } from "@opencode/plugin";

/**
 * Thin OpenCode V2 plugin adapter.
 * All guardrail logic lives in `.agents/hooks/` as the single source of truth;
 * this adapter simply bridges OpenCode V2 `execute.before` into the shared Python hooks.
 */
function runHook(script: string, payload: Record<string, unknown>): void {
  const res = spawnSync("python3", [script], {
    input: JSON.stringify(payload),
    encoding: "utf-8",
  });
  if (res.status !== 0) {
    const reason = (res.stderr || res.stdout || "Blocked by harness hook").trim();
    throw new Error(reason);
  }
}

export default Plugin.define({
  id: "debatemeet-repo-guard",
  setup(ctx) {
    ctx.tool.hook("execute.before", (event) => {
      const tool = String(event.tool ?? "");
      const input = (event.input ?? {}) as Record<string, unknown>;
      const cwd = process.cwd();

      if (tool === "shell") {
        runHook(".agents/hooks/git-guard.py", { tool_input: input, cwd });
      } else if (tool === "read" || tool === "edit" || tool === "write") {
        runHook(".agents/hooks/secret-and-harness-guard.py", {
          tool_name: tool,
          tool_input: input,
          cwd,
        });
      }
    });
  },
});

// refract end-of-turn check: runs the project's test command when a session goes idle.
const TEST_COMMAND = {{TEST_COMMAND_JSON}}
const TIMEOUT_MS = 120_000
const KILL_GRACE_MS = 5_000
export const RefractCheck = async ({ client, directory }) => {
  let running = false
  let rerun = false
  const warn = async (message) => {
    try {
      await client.tui.showToast({ body: { message, variant: "warning" } })
    } catch {
      // No TUI to show it in (for example a headless run).
    }
  }
  // Run the command as its own process group, so a timeout stops everything it started.
  const runOnce = () =>
    new Promise((resolve, reject) => {
      const proc = Bun.spawn(["sh", "-c", TEST_COMMAND], {
        cwd: directory,
        detached: true,
        stdin: "ignore",
        stdout: "ignore",
        stderr: "ignore",
      })
      const killGroup = (signal) => {
        try {
          process.kill(-proc.pid, signal)
        } catch {
          // The group has already exited.
        }
      }
      let timedOut = false
      const timer = setTimeout(() => {
        timedOut = true
        killGroup("SIGTERM")
        setTimeout(() => killGroup("SIGKILL"), KILL_GRACE_MS)
      }, TIMEOUT_MS)
      proc.exited.then((code) => {
        clearTimeout(timer)
        resolve({ code, timedOut })
      }, reject)
    })
  const check = async () => {
    do {
      rerun = false
      try {
        const { code, timedOut } = await runOnce()
        if (timedOut) await warn(`refract: test command timed out: ${TEST_COMMAND}`)
        else if (code !== 0) await warn(`refract: test command failed: ${TEST_COMMAND}`)
      } catch {
        await warn(`refract: test command could not run: ${TEST_COMMAND}`)
      }
    } while (rerun)
    running = false
  }
  return {
    event: async ({ event }) => {
      if (event.type !== "session.idle") return
      if (running) {
        rerun = true
        return
      }
      running = true
      void check()
    },
  }
}

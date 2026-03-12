#!/usr/bin/env node

/**
 * tushare-mcp-server CLI launcher
 * Sets up Python environment and runs the MCP server.
 */

const { spawn, execSync } = require("child_process");
const path = require("path");
const fs = require("fs");

const ROOT = path.resolve(__dirname, "..");
const SERVER_PY = path.join(ROOT, "server.py");
const VENV_DIR = path.join(ROOT, ".venv");
const REQUIREMENTS = path.join(ROOT, "requirements.txt");

function getPython() {
  // Check venv first
  const venvPy = path.join(VENV_DIR, "bin", "python");
  if (fs.existsSync(venvPy)) return venvPy;

  // Check system python
  for (const cmd of ["python3", "python"]) {
    try {
      execSync(`${cmd} --version`, { stdio: "ignore" });
      return cmd;
    } catch {}
  }
  return null;
}

function ensureVenv(pythonCmd) {
  if (fs.existsSync(path.join(VENV_DIR, "bin", "python"))) {
    return path.join(VENV_DIR, "bin", "python");
  }

  process.stderr.write("[tushare-mcp] Creating Python venv...\n");
  execSync(`${pythonCmd} -m venv "${VENV_DIR}"`, { stdio: "inherit" });

  const venvPy = path.join(VENV_DIR, "bin", "python");
  process.stderr.write("[tushare-mcp] Installing dependencies...\n");
  execSync(`"${venvPy}" -m pip install --quiet -r "${REQUIREMENTS}"`, {
    stdio: "inherit",
  });

  return venvPy;
}

function main() {
  let python = getPython();

  if (!python) {
    process.stderr.write(
      "[tushare-mcp] Error: Python 3.10+ is required but not found.\n" +
        "Please install Python from https://www.python.org/downloads/\n"
    );
    process.exit(1);
  }

  // If not using venv python, set up venv
  if (!python.includes(".venv")) {
    python = ensureVenv(python);
  }

  // Check if dependencies are installed
  try {
    execSync(`"${python}" -c "import mcp; import httpx"`, { stdio: "ignore" });
  } catch {
    process.stderr.write("[tushare-mcp] Installing dependencies...\n");
    execSync(`"${python}" -m pip install --quiet -r "${REQUIREMENTS}"`, {
      stdio: "inherit",
    });
  }

  // Launch the MCP server
  const child = spawn(python, [SERVER_PY], {
    stdio: "inherit",
    env: { ...process.env },
  });

  child.on("exit", (code) => process.exit(code ?? 0));
  child.on("error", (err) => {
    process.stderr.write(`[tushare-mcp] Failed to start: ${err.message}\n`);
    process.exit(1);
  });
}

main();

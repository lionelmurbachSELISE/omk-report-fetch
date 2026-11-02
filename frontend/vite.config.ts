import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Mirror the production nginx setup so relative `/api/...` calls
    // (CSV / accounting export) reach the FastAPI backend in dev too.
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        // Accounting/CSV exports fan out over many branches and pages and can
        // run long for large date ranges (2+ months × 5 branches = 10+ min).
        // Production nginx proxy_read_timeout needs to match if deploying long runs.
        timeout: 900000,
        proxyTimeout: 900000,
      },
    },
  },
});

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: "0.0.0.0",
    allowedHosts: ["evaluation_microfrontend"],
    proxy: {
      "/api/eval": {
        target: "http://evaluation_infra:8001",
        rewrite: (path) => path.replace(/^\/api\/eval/, "/api/v1"),
      },
      "/api/datasets": {
        target: "http://dataset_manager:8002",
        rewrite: (path) => path.replace(/^\/api\/datasets/, "/api/v1"),
      },
    },
  },
});
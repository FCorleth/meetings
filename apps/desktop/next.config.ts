import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  reactCompiler: true,
  /* 
  Configuração `output: "export"` faz com que o Next não gere servidor
  Node.js para ter menos complexidade com o Electron e FastAPI
  */
  output: "export",
  /* 
  O <Image /> do Next exige otimização usando rotas do servidor Node.js
  */
  images: { unoptimized: true },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;

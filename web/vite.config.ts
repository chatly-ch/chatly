import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig(({ command, mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [
      react(),
      tailwindcss()
    ],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, 'src'),
        crypto: 'crypto-browserify',
      },
    },
    css: {preprocessorOptions: {less: {javascriptEnabled: true},},},
    server: {
      host: '0.0.0.0',
      port: 3001,
      allowedHosts: true,
      proxy: env.NODE_ENV === 'development' ? {
        '/chat': {
          target: env.SERVICE_BASE_URL,
          changeOrigin: true,
          logLevel: 'debug' // 显示代理详细日志
        },
        '/conversation_id': {
          target: env.SERVICE_BASE_URL,
          changeOrigin: true,
          logLevel: 'debug' // 显示代理详细日志
        },
      }: '',
    },
    define: {
      // 一定要序列化，否则打包时会报错
      SERVICE_BASE_URL: JSON.stringify(env.SERVICE_BASE_URL),
    },
    build: {
      outDir: 'dist',
      sourcemap: false,
      minify: 'terser' as const,
      rollupOptions: {output: {inlineDynamicImports: true},},
      cssCodeSplit: false,
    },
  }
});

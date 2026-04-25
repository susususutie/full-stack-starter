import react from '@vitejs/plugin-react-swc';
import { defineConfig, loadEnv } from 'vite';

function getProxyTarget(mode) {
  const env = loadEnv(mode, process.cwd(), '');
  return env.VITE_PROXY_TARGET || 'http://127.0.0.1:5000';
}

export default defineConfig(({ mode }) => ({
  plugins: [react()],
  build: {
    outDir: 'dist',
    minify: 'esbuild',
    sourcemap: false,
    target: ['chrome100', 'edge100', 'firefox100', 'safari15']
  },
  esbuild: {
    drop: mode === 'development' ? [] : ['console', 'debugger']
  },
  server: {
    port: 3000,
    strictPort: true,
    proxy: {
      '/api/data_center': {
        target: getProxyTarget(mode),
        changeOrigin: true,
        secure: false
      },
      '/api/auth': {
        target: getProxyTarget(mode),
        changeOrigin: true,
        secure: false
      },
      '/api/user': {
        target: getProxyTarget(mode),
        changeOrigin: true,
        secure: false
      },
      '/api/health': {
        target: getProxyTarget(mode),
        changeOrigin: true,
        secure: false
      },
      '/swagger': {
        target: getProxyTarget(mode),
        changeOrigin: true,
        secure: false
      }
    }
  },
  preview: {
    port: 3000,
    strictPort: true
  }
}));

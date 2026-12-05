import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
export default defineConfig({plugins:[react()],base:'./',build:{chunkSizeWarningLimit:1400,rollupOptions:{input:{main:'index.html',crossReview:'cross-review.html'}}}});

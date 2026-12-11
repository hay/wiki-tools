import vue from '@vitejs/plugin-vue';

export default {
    base : './',
    build : {
        // Keep the manifest in dist/ itself, Hay::getViteOpts() derives asset URLs from its directory
        manifest : 'manifest.json',
        rollupOptions : {
            input : './js/main.js'
        }
    },
    plugins : [vue()]
};
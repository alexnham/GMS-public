const webpack = require('webpack');

module.exports = function override(config) {
    const fallback = config.resolve.fallback || {};
    Object.assign(fallback, {
        "crypto": require.resolve("crypto-browserify"),
        "stream": require.resolve("stream-browserify"),
        "assert": require.resolve("assert"),
        "http": require.resolve("stream-http"),
        "https": require.resolve("https-browserify"),
        "os": require.resolve("os-browserify"),
        "url": require.resolve("url"),
        "zlib": require.resolve("browserify-zlib"),
        "path": require.resolve("path-browserify"),
        "vm": require.resolve("vm-browserify"),
    });
    config.resolve.fallback = fallback;

    // Add source-map-loader to handle missing source maps warnings
    config.module = config.module || {};
    config.module.rules = (config.module.rules || []).concat([
        {
            enforce: 'pre',
            test: /\.js$/,
            exclude: /node_modules/,
            loader: 'source-map-loader',
            options: {
                filterSourceMappingUrl: () => false, // Ignore all source maps
            },
        },
    ]);

    config.plugins = (config.plugins || []).concat([
        new webpack.ProvidePlugin({
            process: 'process/browser',
            Buffer: ['buffer', 'Buffer']
        })
    ]);

    config.stats = {
        warningsFilter: (warning) => warning.message.includes('source-map-loader'),
    };

    return config;
};

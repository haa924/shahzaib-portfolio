const path = require("path");
const HtmlWebpackPlugin = require("html-webpack-plugin");

module.exports = {
  // Entry point of the app
  entry: "./src/index.js",

  // Output configuration
  output: {
    path: path.resolve(__dirname, "dist"),
    filename: "bundle.js",
    clean: true, // clean the dist folder before build
  },

  // Mode
  mode: "development",

  // Dev Server
  devServer: {
    static: {
      directory: path.join(__dirname, "public"),
    },
    compress: true,
    port: 8080,
    hot: true,
    open: true,
  },

  // Module rules
  module: {
    rules: [
      {
        test: /\.(js|jsx)$/, // .js or .jsx files
        exclude: /node_modules/,
        use: {
          loader: "babel-loader",
          options: {
            presets: ["@babel/preset-env", "@babel/preset-react"],
          },
        },
      },
      {
        test: /\.css$/, // .css files
        use: ["style-loader", "css-loader"],
      },
    ],
  },

  // Resolve extensions
  resolve: {
    extensions: [".js", ".jsx"],
  },

  // Plugins
  plugins: [
    new HtmlWebpackPlugin({
      template: "./public/index.html",
      filename: "index.html",
    }),
  ],
};

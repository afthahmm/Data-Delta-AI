import js from "@eslint/js";
import globals from "globals";
import react from "eslint-plugin-react";
export default [
  js.configs.recommended,
  {
    files: ["src/**/*.{jsx,js}"],
    languageOptions: {
      globals: globals.browser,
      parserOptions: { ecmaFeatures: { jsx: true } },
    },
    plugins: { react },
    rules: { "react/jsx-uses-vars": "error", "react/jsx-key": "error" },
  },
];

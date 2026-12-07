"use strict";

const { createRequire } = require("node:module");

const { readHandbook } = require("./catalog");

// The highlight plugin of HonKit reports "Unknown language" for ```hcl and
// leaves the block plain. highlight.js is a dependency of that plugin and not
// of this repository, so reach the copy it loads through HonKit to add HCL.
const honkit = createRequire(require.resolve("honkit/package.json"));
const highlight = createRequire(honkit.resolve("@honkit/honkit-plugin-highlight/package.json"));
highlight("highlight.js").registerLanguage("hcl", require("./hcl"));

// _layouts/website/languages.html replaces the language selection page of the
// theme: HonKit looks for templates in the book, then in each plugin, and
// theme-default comes last.
module.exports = {
  website: {
    assets: "./assets",
    js: ["handbooks.js"],
    css: ["handbooks.css"],
  },
  hooks: {
    // The language selection page lists each language with its own
    // description, which lives in <lang>/book.json, out of the template's reach.
    config(config) {
      if (this.isLanguageBook() || !this.isMultilingual()) {
        return config;
      }
      const { languages } = readHandbook(this.resolve("."));
      config.pluginsConfig.handbooks = { ...config.pluginsConfig.handbooks, languages };
      return config;
    },
  },
};

"use strict";

// HCL (the language of Terraform configurations) for highlight.js, which ships
// without a grammar for it.
module.exports = function hcl(hljs) {
  const IDENT = /[A-Za-z_][\w-]*/;
  const KEYWORDS = {
    keyword: "for in if else endif endfor",
    literal: "true false null",
    type: "any bool list map number object set string tuple",
  };

  // Shared by the top level, { ... } and ${ ... }, which nest in each other.
  const expression = [];

  const INTERPOLATION = { scope: "subst", begin: /[$%]\{/, end: /\}/, keywords: KEYWORDS, contains: expression };
  // "$${" and "%%{" stand for a literal "${" and "%{"
  const TEMPLATE = [{ match: /\$\$\{|%%\{/ }, INTERPOLATION];

  expression.push(
    hljs.HASH_COMMENT_MODE,
    hljs.C_LINE_COMMENT_MODE,
    hljs.C_BLOCK_COMMENT_MODE,
    // <<EOT ... EOT and <<-EOT ... EOT
    hljs.END_SAME_AS_BEGIN({
      scope: "string",
      begin: /<<-?([A-Za-z_]\w*)/,
      end: /^[ \t]*([A-Za-z_]\w*)$/,
      contains: TEMPLATE,
    }),
    { scope: "string", begin: /"/, end: /"/, contains: [hljs.BACKSLASH_ESCAPE, ...TEMPLATE] },
    hljs.C_NUMBER_MODE,
    // the type of a block: resource "local_file" "config" {
    {
      match: [/^[ \t]*/, IDENT, /(?=(?:[ \t]+(?:"[^"\n]*"|[A-Za-z_][\w-]*))*[ \t]*\{)/],
      scope: { 2: "keyword" },
    },
    // the name of an argument: filename = "..."
    { scope: "attr", match: /\b[A-Za-z_][\w-]*(?=[ \t]*=(?![=>]))/ },
    { scope: "title.function", match: /\b[A-Za-z_][\w-]*(?=\()/ },
    // var.list and each.value.set are references, whatever the keywords say
    { match: /\.[A-Za-z_][\w-]*/ },
    { begin: /\{/, end: /\}/, keywords: KEYWORDS, contains: expression },
  );

  return {
    name: "HCL",
    aliases: ["terraform", "tf"],
    keywords: KEYWORDS,
    contains: expression,
  };
};

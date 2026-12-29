export default [{
  files: ["**/*.js"],
  rules: {
    "no-unused-vars": "error",
    "no-unreachable": "error",
    "no-dupe-keys": "error",
    "no-constant-condition": "error",
    "no-fallthrough": "error",
    "no-redeclare": "error",
    "no-undef": "error",
    "eqeqeq": "error"
  },
  languageOptions: {globals: Object.fromEntries("window document devicePixelRatio performance matchMedia Blob Response DecompressionStream TextDecoder atob addEventListener requestAnimationFrame console".split(" ").map(x=>[x,"readonly"]))}
}];

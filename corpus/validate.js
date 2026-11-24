const readline = require("readline");
const { tdValidator } = require("@thing-description-playground/core");

const options = { checkDefaults: false, checkJsonLd: false, checkTmConformance: false };

async function main() {
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  for await (const line of rl) {
    if (!line.trim()) continue;
    const { key, td } = JSON.parse(line);
    let result;
    try {
      const { report } = await tdValidator(JSON.stringify(td), () => {}, options);
      const failed = ["json", "schema"].filter((k) => report[k] === "failed");
      result = { key, valid: failed.length === 0, failed };
    } catch (err) {
      result = { key, valid: false, failed: ["error: " + String(err).slice(0, 200)] };
    }
    process.stdout.write(JSON.stringify(result) + "\n");
  }
}

main();

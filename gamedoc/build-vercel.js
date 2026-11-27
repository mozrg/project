const fs = require('node:fs');
const path = require('node:path');
const { staticFiles } = require('./server');

const output = path.join(__dirname, 'public');
fs.mkdirSync(output, { recursive: true });
for (const entry of fs.readdirSync(output, { withFileTypes: true })) {
  if (!entry.isFile() || !staticFiles.includes(entry.name)) {
    throw new Error(`Unexpected entry in public/: ${entry.name}`);
  }
}
for (const file of staticFiles) {
  fs.copyFileSync(path.join(__dirname, file), path.join(output, file));
}

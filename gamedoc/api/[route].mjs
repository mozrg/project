import { get, put } from '@vercel/blob';
import server from '../server.js';

const key = 'gamedoc/project.json';
const hasStorage = Boolean(process.env.BLOB_STORE_ID || process.env.BLOB_READ_WRITE_TOKEN);

async function loadProject() {
  if (hasStorage) {
    const blob = await get(key, { access: 'private', useCache: false });
    if (blob) return new Response(blob.stream).json();
  }
  return server.load();
}

async function saveProject(state) {
  await put(key, JSON.stringify(state), {
    access: 'private',
    contentType: 'application/json',
    allowOverwrite: true,
  });
}

export default server.createApi({
  password: process.env.EDIT_PASSWORD,
  loadProject,
  saveProject: hasStorage ? saveProject : null,
  cloud: true,
});

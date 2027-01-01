// Opens a game's compressed GLB (meshopt + KTX2) and writes a plain one (PNG textures) that Blender can read.
// Run from a folder with node_modules (@gltf-transform/core, extensions, meshoptimizer, pngjs) plus three's basis transcoder as bt.cjs + basis_transcoder.wasm:
//   node unpack.mjs OUTDIR in1.glb in2.glb ...
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const req = createRequire(process.cwd() + '/x.js');
const { ALL_EXTENSIONS } = req('@gltf-transform/extensions'); const { MeshoptDecoder } = req('meshoptimizer'); const { PNG } = req('pngjs');
const core = req('@gltf-transform/core');
const B = await new Promise(r => req('./bt.cjs')({ wasmBinary: fs.readFileSync('basis_transcoder.wasm') }).then(m => r(m))); B.initializeBasis();
await MeshoptDecoder.ready;
const io = new core.NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const [out, ...files] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
for (const f of files) {
  try {
    const d = await io.read(f);
    for (const t of d.getRoot().listTextures()) if (t.getMimeType() === 'image/ktx2') {
      const k = new B.KTX2File(new Uint8Array(t.getImage())); const w = k.getWidth(), h = k.getHeight(); k.startTranscoding();
      const b = new Uint8Array(k.getImageTranscodedSizeInBytes(0, 0, 0, 13)); k.transcodeImage(b, 0, 0, 0, 13, 0, -1, -1); k.close(); k.delete();
      const p = new PNG({ width: w, height: h }); p.data = Buffer.from(b); t.setImage(PNG.sync.write(p)).setMimeType('image/png');
    }
    for (const e of d.getRoot().listExtensionsUsed()) if (/meshopt|basisu/.test(e.extensionName)) e.dispose();
    await io.write(path.join(out, path.basename(f)), d); console.log('ok', path.basename(f));
  } catch (e) { console.log('FAIL', f, String(e).slice(0, 160)); }
}

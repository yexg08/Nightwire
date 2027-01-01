#!/usr/bin/env bun
// prepara una compilacion ya hecha para publicarla sin recompilar (nightwire-release.yml)
// pone el numero de release y updateUrl en product.json, rehace el zip con su feed y arma el instalador
// y un instalador base con un numero menos para probar a mano la actualizacion
// env TAGS son las etiquetas ya publicadas separadas por espacios o lineas
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { displayVersion, writeFeedEntries } from '../package/app-files.ts';

interface Product {
	nameShort: string;
	version: string;
	release: number;
	commit: string;
	date: string;
	quality: string;
	updateUrl: string;
}

interface Feed {
	url: string;
	sha256hash: string;
	release: number;
}

const readJson = <T>(path: string) => JSON.parse(readFileSync(path, 'utf8')) as T;

const root = process.cwd();
const overlay = readJson<Product>(join(root, 'port/product.json'));
const target = join(root, 'native/target');
const folder = join(target, `${overlay.nameShort}-win32-x64`);
const productPath = join(folder, 'resources/app/product.json');
const product = readJson<Product>(productPath);

// el siguiente al mayor ya publicado de esta version (o el del repo si es mayor)
const published = (process.env.TAGS ?? '')
	.split(/\s+/)
	.filter(tag => tag.startsWith(`v${product.version}.`))
	.map(tag => Number(tag.split('.').at(-1)))
	.filter(Number.isInteger);
product.release = Math.max(overlay.release, product.release, ...published.map(release => release + 1));
product.updateUrl = overlay.updateUrl;
writeFileSync(productPath, JSON.stringify(product, null, '\t'));

const version = displayVersion(product);
const archive = join(target, `${product.nameShort}-${version}-win32-x64.zip`);
rmSync(archive, { force: true });
await Bun.$`7z a -tzip -mx=7 -bso0 ${archive} ${join(folder, '*')}`;
await writeFeedEntries(archive, product, 'win32', 'x64');
await Bun.$`bun port/tools/windows/user-setup`;
await Bun.$`bun port/tools/windows/user-setup`.env({ ...process.env, OUT: join(target, 'base'), RELEASE: String(product.release - 1) });

// el feed del instalador debe apuntar al release que se va a crear y llevar su hash
const setup = `${product.nameShort}UserSetup-x64-${version}.exe`;
const feed = readJson<Feed>(join(target, 'win32-x64-user.json'));
const hash = new Bun.CryptoHasher('sha256').update(await Bun.file(join(target, setup)).arrayBuffer()).digest('hex');
const url = `${overlay.updateUrl}/download/v${version}/${setup}`;
if (feed.url !== url || feed.sha256hash !== hash || feed.release !== product.release) {
	throw new Error(`el feed no coincide con el instalador: ${JSON.stringify(feed)}`);
}
console.log(`listo: ${version} desde el commit ${product.commit}`);

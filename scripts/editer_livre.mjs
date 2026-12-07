#!/usr/bin/env node
// Edition Word et PDF du livre avec le moteur du skill dossier (etape 20 du plan, skill arpenteur).
//
//   python3 scripts/editer_livre.py [--direction]       (prepare la source)
//   node scripts/editer_livre.mjs [--source livre/edition/source/<livre>[-direction].md] [--travail livre/edition/travail]
//
// Sans --source : la source du livre complet, nommee d'apres la cle "livre" de strategie.json.
// Reprend scripts/build.mjs du skill dossier (memes modules : parse, check, writer, browser, brand),
// sans modifier le skill, avec trois differences dues a la taille du livre (plus de cinq cents pages) :
//   - la conversion LibreOffice a un delai d'une heure au lieu de quatre minutes ;
//   - les seules erreurs du controle tolerees sont les ellipses de citation « [...] », que le controle du skill
//     prend pour des trous ; toute autre erreur arrete l'edition ;
//   - les pages sont rendues en PNG dans le dossier de travail, avec une planche contact par tranche de 40 pages.
// Le .docx et le .pdf finaux sont copies dans livre/edition/ ; le dossier de travail est ignore par git.
// Le skill se trouve dans ~/.claude/skills/dossier, ou dans DOSSIER_SKILL.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execFileSync } from 'child_process';
import { fileURLToPath, pathToFileURL } from 'url';

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SKILL = process.env.DOSSIER_SKILL || path.join(os.homedir(), '.claude', 'skills', 'dossier');
const lib = async m => import(pathToFileURL(path.join(SKILL, 'scripts', m)).href);
const { parseSource } = await lib('lib/parse.mjs');
const { writeDocx } = await lib('lib/writer.mjs');
const { renderCover, renderBar, contactSheet, closeBrowser } = await lib('lib/browser.mjs');
const { brandName, loadBrand, brandTheme, installBrandFonts } = await lib('lib/brand.mjs');
const { lint } = await lib('check.mjs');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const config = JSON.parse(fs.readFileSync(path.join(RACINE, 'strategie.json'), 'utf8'));
const livreStem = path.basename(config.livre || 'livre/strategie.md', '.md');
const srcPath = path.resolve(RACINE, opt('--source', `livre/edition/source/${livreStem}.md`));
const travail = path.resolve(RACINE, opt('--travail', 'livre/edition/travail'));
const livraison = path.join(RACINE, 'livre', 'edition');
const t0 = Date.now();
const log = m => console.log(`[${Math.round((Date.now() - t0) / 1000)} s] ${m}`);

const srcDir = path.dirname(srcPath);
const { meta, blocks } = parseSource(fs.readFileSync(srcPath, 'utf8'));
meta.__dir = srcDir;
const lang = (meta.lang || 'fr').slice(0, 2);
// marque : celle que la source nomme (cle marque_edition de strategie.json), aucune par defaut
const brand = String(meta.brand || 'none') === 'none' ? null : loadBrand(brandName(undefined, meta));
if (meta.brand && String(meta.brand) !== 'none' && !brand) throw new Error(`marque ${meta.brand} introuvable dans le skill dossier`);
if (brand) {
  for (const k of ['author', 'confidential']) if (!meta[k] && brand[k]) meta[k] = brand[k];
  installBrandFonts(brand);
}
log(`marque : ${brand ? brand.name : 'aucune'}`);
meta.__brand = brand;
const theme = chargerTheme(meta.theme || 'sobre');
fs.mkdirSync(path.join(travail, 'figures'), { recursive: true });
const slug = meta.file;

// 1. controle de la source
const rapport = lint(meta, blocks, srcDir);
const ellipse = e => /placeholder left in/.test(e);
const bloquantes = rapport.errors.filter(e => !ellipse(e));
const tolerees = rapport.errors.filter(ellipse);
log(`controle : ${rapport.errors.length} erreur(s) dont ${tolerees.length} ellipse(s) de citation toleree(s), ${rapport.warnings.length} avertissement(s)`);
for (const e of tolerees) {
  const extrait = e.match(/placeholder left in "(.{0,40})/)[1];
  const para = paragraphesSource().find(p => p.includes(extrait));
  if (!para || /\b(TODO|TBD|FIXME|XXX|lorem ipsum)\b|à compléter|\?\?\?/i.test(para) || !para.includes('[...]')) {
    bloquantes.push(`${e} (pas une ellipse de citation)`);
  }
}
if (bloquantes.length) { bloquantes.forEach(e => console.log(`  ERREUR ${e}`)); process.exit(1); }
fs.writeFileSync(path.join(travail, 'avertissements.txt'), rapport.warnings.join('\n') + '\n');

try {
  // 2. page de garde
  const cover = await renderCover(path.join(travail, 'figures', '_cover.png'), theme, meta.paper);
  if (brand && brand.topBar) cover.bar = await renderBar(path.join(travail, 'figures', '_bar.png'), brand.topBar, meta.paper);
  // 3. deux ou trois passes pour les numeros de page du sommaire
  const docxPath = path.join(travail, `${slug}.docx`);
  const pdfPath = path.join(travail, `${slug}.pdf`);
  let res = await writeDocx({ meta, blocks, theme, figures: {}, cover, tocPages: null });
  fs.writeFileSync(docxPath, res.buffer);
  log(`passe 1 : Word ecrit (${(res.buffer.length / 1e6).toFixed(1)} Mo)`);
  versPdf(docxPath, travail);
  let pages = pagesDesTitres(pdfPath, res.outline, lang);
  log(`passe 1 : PDF ecrit, ${Object.keys(pages).length}/${res.outline.length} titres trouves`);
  for (let passe = 2; passe <= 3; passe++) {
    res = await writeDocx({ meta, blocks, theme, figures: {}, cover, tocPages: pages });
    fs.writeFileSync(docxPath, res.buffer);
    versPdf(docxPath, travail);
    const encore = pagesDesTitres(pdfPath, res.outline, lang);
    const stable = Object.keys(encore).length === Object.keys(pages).length && Object.keys(encore).every(k => encore[k] === pages[k]);
    pages = encore;
    log(`passe ${passe} : ${stable ? 'numeros stables' : 'numeros changes'}`);
    if (stable) break;
  }
  const manquants = res.outline.filter(o => !pages[o.anchor]).map(o => o.text);
  if (manquants.length) log(`page introuvable pour : ${manquants.join(' | ')}`);

  // 4. pages en PNG et planches contact par tranche de 40 pages
  const dirPages = path.join(travail, 'pages');
  fs.rmSync(dirPages, { recursive: true, force: true });
  fs.mkdirSync(dirPages);
  execFileSync('pdftoppm', ['-png', '-r', '110', pdfPath, path.join(dirPages, 'page')], { maxBuffer: 1 << 26 });
  const pngs = fs.readdirSync(dirPages).filter(f => f.endsWith('.png')).sort().map(f => path.join(dirPages, f));
  const dirPlanches = path.join(travail, 'planches');
  fs.rmSync(dirPlanches, { recursive: true, force: true });
  fs.mkdirSync(dirPlanches);
  for (let i = 0; i < pngs.length; i += 40) {
    await contactSheet(pngs.slice(i, i + 40), path.join(dirPlanches, `planche-${String(i / 40 + 1).padStart(3, '0')}.png`), 8);
  }
  log(`${pngs.length} pages rendues, ${Math.ceil(pngs.length / 40)} planches`);

  fs.copyFileSync(docxPath, path.join(livraison, `${slug}.docx`));
  fs.copyFileSync(pdfPath, path.join(livraison, `${slug}.pdf`));
  const resume = {
    source: path.relative(RACINE, srcPath), docx: `livre/edition/${slug}.docx`, pdf: `livre/edition/${slug}.pdf`,
    pages: pngs.length, ...res.counts, avertissements: rapport.warnings.length, ellipses_tolerees: tolerees.length,
    sommaire: res.outline.map(o => ({ niveau: o.level, titre: o.text, page: pages[o.anchor] || null })),
  };
  fs.writeFileSync(path.join(livraison, `rapport-${slug}.json`), JSON.stringify(resume, null, 2) + '\n');
  log(`livre/edition/${slug}.docx et .pdf : ${pngs.length} pages`);
} finally {
  await closeBrowser();
}

function paragraphesSource() {
  return fs.readFileSync(srcPath, 'utf8').split(/\n\s*\n/).map(p => p.replace(/[*`]/g, '').replace(/^\s*[-+] /gm, '').replace(/\s+/g, ' '));
}

function chargerTheme(nom) {
  const t = JSON.parse(fs.readFileSync(path.join(SKILL, 'themes', `${nom}.json`), 'utf8'));
  const base = t.extends ? JSON.parse(fs.readFileSync(path.join(SKILL, 'themes', `${t.extends}.json`), 'utf8')) : null;
  const fusion = base ? { ...base, ...t, colors: { ...base.colors, ...t.colors }, sizes: { ...base.sizes, ...t.sizes }, layout: { ...base.layout, ...t.layout }, fonts: { ...base.fonts, ...t.fonts } } : t;
  return brandTheme(fusion, brand);
}

function versPdf(docx, dir) {
  const bin = ['soffice', 'libreoffice', '/snap/bin/libreoffice']
    .find(b => { try { execFileSync('sh', ['-c', `command -v "${b}"`], { stdio: 'ignore' }); return true; } catch { return fs.existsSync(b); } });
  if (!bin) throw new Error('LibreOffice introuvable');
  const profil = path.join(dir, '.lo-profile');
  execFileSync(bin, [`-env:UserInstallation=file://${profil}`, '--headless', '--convert-to', 'pdf:writer_pdf_Export:{"UseLosslessCompression":{"type":"boolean","value":"true"},"ReduceImageResolution":{"type":"boolean","value":"false"},"ExportBookmarks":{"type":"boolean","value":"true"}}', '--outdir', dir, docx], { stdio: 'ignore', timeout: 3600000 });
  if (!fs.existsSync(docx.replace(/\.docx$/, '.pdf'))) throw new Error('LibreOffice n\'a pas produit de PDF (en paquet snap, il ne peut pas ecrire sous /tmp : placer le depot sous le dossier personnel)');
}

// Meme recherche que build.mjs du skill : la page ou chaque titre apparait dans le texte du PDF.
function pagesDesTitres(pdf, outline, lang) {
  const txt = execFileSync('pdftotext', ['-layout', pdf, '-'], { maxBuffer: 1 << 30 }).toString();
  const pages = txt.split('\f').map(p => p.split('\n').filter(l => !/\.{5,}\s*\d+\s*$/.test(l)).map(norm));
  const label = lang === 'en' ? 'CHAPTER' : 'CHAPITRE';
  const trouve = {};
  let from = 0;
  // Difference avec build.mjs : un titre long passe a la ligne, et sa forme complete peut alors n'etre trouvee que
  // bien plus loin (un renvoi dans l'annexe A) ; on retient la plus proche des recherches, complete et courte.
  const premiere = (debut, f) => pages.findIndex((p, i) => i >= debut && p.some(f));
  for (const o of outline) {
    const want = norm(`${o.num || ''} ${o.text}`).slice(0, 34);
    const hits = [premiere(from, l => l.startsWith(want))];
    if (o.level === 1 && o.num) hits.push(premiere(from, l => l.replace(/ /g, '') === norm(`${label} ${o.num}`).replace(/ /g, '')));
    if (o.level === 1 || hits[0] < 0) hits.push(premiere(from, l => l.startsWith(want.slice(0, 18))));
    const ok = hits.filter(h => h >= 0);
    const hit = ok.length ? Math.min(...ok) : -1;
    if (hit >= 0) { trouve[o.anchor] = hit + 1; from = hit; }
  }
  return trouve;
}

function norm(s) { return s.replace(/\s+/g, ' ').trim().toLowerCase(); }

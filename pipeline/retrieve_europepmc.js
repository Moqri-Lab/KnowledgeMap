// Retrieval step, run in a browser page (Europe PMC's REST API allows CORS).
// The cloud container could not reach PubMed or Europe PMC directly, so search
// and full-text download run here and only the extracted passages are passed on.
//
// Usage: paste into a page's console, then
//   await meccogSearch('(APOE4 OR "ApoE4" OR "apolipoprotein E4") AND (endosom* AND pH)', 200)
//   await meccogPassages('29946028', /apoe|endosom|ph\b|nhe6|lysosom/i)

const EPMC = 'https://www.ebi.ac.uk/europepmc/webservices/rest';

// 1. Search: returns [{pmid, pmcid, doi, title, year, isOA, citedBy}]
async function meccogSearch(query, max = 100) {
  const out = []; let cursor = '*';
  while (out.length < max) {
    const u = `${EPMC}/search?query=${encodeURIComponent(query)}&format=json&pageSize=100&cursorMark=${encodeURIComponent(cursor)}&resultType=lite`;
    const j = await fetch(u).then(r => r.json());
    for (const r of j.resultList.result) out.push({
      pmid: r.pmid, pmcid: r.pmcid, doi: r.doi, title: r.title,
      year: r.pubYear, isOA: r.isOpenAccess === 'Y', citedBy: r.citedByCount,
      type: (r.pubType || '')});
    if (!j.nextCursorMark || j.nextCursorMark === cursor || !j.resultList.result.length) break;
    cursor = j.nextCursorMark;
  }
  return out.slice(0, max);
}

// 2. Citations of / references from a seed paper (citation-graph expansion)
async function meccogCitations(pmid, kind = 'citations', max = 1000) {
  const u = `${EPMC}/MED/${pmid}/${kind}?format=json&pageSize=${max}`;
  const j = await fetch(u).then(r => r.json());
  const list = kind === 'citations' ? j.citationList?.citation : j.referenceList?.reference;
  return (list || []).map(c => ({pmid: c.id, title: c.title, year: c.pubYear}));
}

// 3. Full text: Europe PMC JATS XML (open-access subset). Returns passages:
//    every results/legend paragraph matching `re`, tagged with its section or figure label.
async function meccogPassages(pmid, re) {
  const meta = (await fetch(`${EPMC}/search?query=EXT_ID:${pmid}%20AND%20SRC:MED&format=json&resultType=core`).then(r => r.json())).resultList.result[0];
  if (!meta) return {pmid, status: 'not_found'};
  const base = {pmid, doi: meta.doi, title: meta.title, pmcid: meta.pmcid, journal: meta.journalInfo?.journal?.title, year: meta.pubYear};
  if (!meta.pmcid) return {...base, status: 'full_text_unavailable', abstract: meta.abstractText};
  const xml = await fetch(`${EPMC}/${meta.pmcid}/fullTextXML`).then(r => r.ok ? r.text() : null);
  if (!xml) return {...base, status: 'full_text_unavailable', abstract: meta.abstractText};
  const d = new DOMParser().parseFromString(xml, 'application/xml');
  const out = [];
  for (const fig of d.querySelectorAll('fig')) {
    const label = fig.querySelector('label')?.textContent || fig.id;
    const cap = fig.querySelector('caption')?.textContent.replace(/\s+/g, ' ').trim();
    if (cap) out.push(`[${label} legend] ${cap}`);
  }
  for (const sec of d.querySelectorAll('body sec')) {
    const title = sec.querySelector(':scope > title')?.textContent || '';
    for (const p of sec.querySelectorAll(':scope > p')) {
      const t = p.textContent.replace(/\s+/g, ' ').trim();
      if (re.test(t)) out.push(`[${title}] ${t}`);
    }
  }
  return {...base, status: 'ok', abstract: meta.abstractText, passages: out};
}

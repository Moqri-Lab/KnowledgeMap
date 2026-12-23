#!/usr/bin/env python3
"""APOE4-amyloid evidence gate. Builds the candidate paper list from PubMed and OpenAlex.

Run:  python3 gate.py            (uses data/cache if present)
      python3 gate.py --fresh    (ignores the cache and queries PubMed and OpenAlex again)

Needs only the Python standard library and internet access. See README.md for the rules.
"""
import csv, json, os, re, sys, time, collections, datetime, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); CACHE = os.path.join(DATA, "cache"); MAN = os.path.join(HERE, "manual")
os.makedirs(CACHE, exist_ok=True)
FRESH = "--fresh" in sys.argv
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
UA = {"User-Agent": "apoe4-gate/1.0"}

# ---------------------------------------------------------------- Rule 1 and 2a: the PubMed query
TITLE = ('(apoe[ti] OR apoe2[ti] OR apoe3[ti] OR apoe4[ti] OR "apo e"[ti] OR "apo e4"[ti] OR "apo e3"[ti] '
         'OR "apolipoprotein e"[ti] OR "apolipoprotein e2"[ti] OR "apolipoprotein e3"[ti] OR "apolipoprotein e4"[ti] '
         'OR "apolipoproteins e"[ti] OR "apolipoprotein epsilon"[ti] OR "apolipoprotein epsilon4"[ti] '
         'OR "apolipoprotein epsilon 4"[ti])')
AMYLOID = ('("Amyloid beta-Peptides"[mh] OR "Plaque, Amyloid"[mh] OR "Cerebral Amyloid Angiopathy"[mh] '
           'OR amyloid*[tiab] OR abeta*[tiab] OR "a beta"[tiab] OR "beta-protein"[tiab] OR "beta protein"[tiab] '
           'OR "beta-peptide"[tiab] OR "beta/a4"[tiab] OR "senile plaque"[tiab] OR "senile plaques"[tiab] '
           'OR "neuritic plaque"[tiab] OR "neuritic plaques"[tiab])')
QUERY = TITLE + " AND " + AMYLOID
# Rule 2b: amyloid-beta named in the title, or at least three times in the abstract
AMY_RE = re.compile(r"amyloid|abeta|a ?beta\b|aβ|βa\b|beta[- ]protein|beta[- ]peptide|beta/a4|a\(beta\)|a-beta"
                    r"|senile plaque|neuritic plaque", re.I)
MIN_ABSTRACT_MENTIONS = 3
# Rule 3: people-only studies
AGE_TAGS = {"Adult", "Middle Aged", "Aged", "Aged, 80 and over", "Young Adult", "Adolescent", "Child"}
# A paper tagged like a study of people is kept if it also carries a tag that only laboratory work gets
LAB_TAGS = {"Protein Binding", "In Vitro Techniques", "Recombinant Proteins", "Cells, Cultured", "Cell Line", "Cell Line, Tumor",
            "Culture Media, Conditioned", "Induced Pluripotent Stem Cells", "Protein Aggregates", "Kinetics"}
REVIEW_TYPES = {"Review", "Systematic Review", "Meta-Analysis"}
# Rule 5 and 6
DROP_TYPES = {"Comment", "Editorial", "News", "Published Erratum", "Retraction of Publication", "Retraction Notice",
              "Expression of Concern"}
# Rule 9: first-author countries removed
EXCLUDED_COUNTRIES = {"China"}          # includes Hong Kong and Macau; Taiwan is separate
# Rule 10: journal cut
JOURNAL_MAX_RATE = 2.0                  # OpenAlex 2-year mean citedness
JOURNAL_MAX_HINDEX = 100                # journals at or above this are spared
JOURNAL_OPEN_YEARS = (2024, 2025)       # must have published in both to count as still publishing


def http(url, data=None, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, UA), timeout=120) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(2 + 3 * i)
    raise err


def cached(name, fn):
    path = os.path.join(CACHE, name)
    if os.path.exists(path) and not FRESH:
        return json.load(open(path))
    out = fn(); json.dump(out, open(path, "w")); return out


# ---------------------------------------------------------------- PubMed
def pubmed_fetch():
    q = urllib.parse.urlencode({"db": "pubmed", "retmode": "json", "tool": "apoe4gate", "term": QUERY, "retmax": 9999}).encode()
    res = json.loads(http(EU + "esearch.fcgi", q))["esearchresult"]
    ids = res["idlist"]; assert int(res["count"]) == len(ids), "more hits than retmax"
    recs = {}
    for i in range(0, len(ids), 200):
        d = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids[i:i + 200]), "retmode": "xml", "tool": "apoe4gate"}).encode()
        root = ET.fromstring(http(EU + "efetch.fcgi", d))
        for a in root.findall("PubmedArticle"):
            mc = a.find("MedlineCitation"); art = mc.find("Article"); auth = art.findall("AuthorList/Author")
            ti = art.find("ArticleTitle")
            recs[mc.findtext("PMID")] = dict(
                title="".join(ti.itertext()) if ti is not None else "",
                abstract=" ".join("".join(t.itertext()) for t in art.findall("Abstract/AbstractText")),
                journal=art.findtext("Journal/ISOAbbreviation") or art.findtext("Journal/Title") or "",
                lang=[l.text for l in art.findall("Language")],
                pt=[t.text for t in art.findall("PublicationTypeList/PublicationType")],
                mesh=[m.findtext("DescriptorName") for m in mc.findall("MeshHeadingList/MeshHeading")],
                year=(art.findtext("Journal/JournalIssue/PubDate/Year") or (art.findtext("Journal/JournalIssue/PubDate/MedlineDate") or "")[:4]),
                vol=art.findtext("Journal/JournalIssue/Volume") or "", issue=art.findtext("Journal/JournalIssue/Issue") or "",
                pages=art.findtext("Pagination/MedlinePgn") or art.findtext("ELocationID") or "",
                first=(auth[0].findtext("LastName") or auth[0].findtext("CollectiveName") or "") if auth else "",
                affs=[[x.text or "" for x in au.findall("AffiliationInfo/Affiliation")] for au in auth])
        time.sleep(0.4)
    return {"date": datetime.date.today().isoformat(), "recs": recs}


# ---------------------------------------------------------------- Country of the first author's first affiliation
COUNTRIES = {"USA": ["usa", "u.s.a", "united states", "u.s."], "UK": ["uk", "u.k.", "united kingdom", "england", "scotland", "wales", "northern ireland"],
 "China": ["china", "p.r. china", "pr china", "people's republic of china", "hong kong", "macau"], "Japan": ["japan"], "Germany": ["germany", "deutschland"],
 "France": ["france"], "Canada": ["canada"], "Italy": ["italy", "italia"], "Spain": ["spain", "españa"], "Netherlands": ["netherlands", "the netherlands"],
 "Sweden": ["sweden"], "Australia": ["australia"], "Israel": ["israel"], "South Korea": ["korea", "south korea", "republic of korea"],
 "Switzerland": ["switzerland"], "Belgium": ["belgium"], "Finland": ["finland"], "Denmark": ["denmark"], "Norway": ["norway"], "Austria": ["austria"],
 "India": ["india"], "Brazil": ["brazil", "brasil"], "Taiwan": ["taiwan"], "Ireland": ["ireland"], "Poland": ["poland"], "Portugal": ["portugal"],
 "Greece": ["greece"], "Russia": ["russia", "russian federation"], "Turkey": ["turkey", "türkiye", "turkiye"], "Iran": ["iran"], "Mexico": ["mexico", "méxico"],
 "Argentina": ["argentina"], "Chile": ["chile"], "Colombia": ["colombia"], "Singapore": ["singapore"], "New Zealand": ["new zealand"], "Hungary": ["hungary"],
 "Czech Republic": ["czech republic", "czechia"], "Saudi Arabia": ["saudi arabia"], "Egypt": ["egypt"], "Luxembourg": ["luxembourg"], "Thailand": ["thailand"],
 "Malaysia": ["malaysia"], "Pakistan": ["pakistan"], "South Africa": ["south africa"], "Slovakia": ["slovakia"], "Slovenia": ["slovenia"], "Croatia": ["croatia"],
 "Serbia": ["serbia"], "Romania": ["romania"], "Estonia": ["estonia"], "Iceland": ["iceland"], "Cuba": ["cuba"], "Qatar": ["qatar"],
 "United Arab Emirates": ["united arab emirates", "uae"], "Lebanon": ["lebanon"], "Nigeria": ["nigeria"], "Indonesia": ["indonesia"], "Vietnam": ["vietnam", "viet nam"],
 "Bulgaria": ["bulgaria"], "Lithuania": ["lithuania"], "Latvia": ["latvia"], "Ukraine": ["ukraine"], "Cyprus": ["cyprus"], "Jordan": ["jordan"], "Uruguay": ["uruguay"],
 "Peru": ["peru"], "Bangladesh": ["bangladesh"], "Kazakhstan": ["kazakhstan"], "Puerto Rico": ["puerto rico"]}
LOOKUP = {n: c for c, ns in COUNTRIES.items() for n in ns}
STATES = set("""alabama alaska arizona arkansas california colorado connecticut delaware florida georgia hawaii idaho illinois indiana iowa kansas kentucky
louisiana maine maryland massachusetts michigan minnesota mississippi missouri montana nebraska nevada ohio oklahoma oregon pennsylvania tennessee texas utah
vermont virginia washington wisconsin wyoming""".split()) | {"new hampshire", "new jersey", "new mexico", "new york", "north carolina", "north dakota",
 "rhode island", "south carolina", "south dakota", "west virginia"}
ABBR = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split())
CITY = {"boston": "USA", "st. louis": "USA", "st louis": "USA", "san francisco": "USA", "new york": "USA", "bethesda": "USA", "chicago": "USA", "durham": "USA",
 "los angeles": "USA", "la jolla": "USA", "philadelphia": "USA", "baltimore": "USA", "seattle": "USA", "houston": "USA", "pittsburgh": "USA", "cleveland": "USA",
 "rochester": "USA", "jacksonville": "USA", "stanford": "USA", "cambridge, ma": "USA", "london": "UK", "oxford": "UK", "cambridge": "UK", "manchester": "UK",
 "tokyo": "Japan", "osaka": "Japan", "kyoto": "Japan", "paris": "France", "lille": "France", "berlin": "Germany", "munich": "Germany", "stockholm": "Sweden",
 "montreal": "Canada", "toronto": "Canada", "tel aviv": "Israel", "beijing": "China", "shanghai": "China", "milan": "Italy", "amsterdam": "Netherlands",
 "melbourne": "Australia", "sydney": "Australia", "perth": "Australia", "kuopio": "Finland", "zurich": "Switzerland"}


def parse_country(aff):
    a = re.sub(r"\S+@\S+", "", aff); a = re.sub(r"electronic address:?", "", a, flags=re.I).strip(" .;,")
    first = a.split(";")[0]
    parts = [x.strip(" .") for x in first.split(",") if x.strip(" .")]
    for tok in reversed(parts[-3:]):
        t = tok.lower(); t2 = re.sub(r"[\d\-]+", " ", t).strip()
        for cand in (t, t2):
            if cand in LOOKUP: return LOOKUP[cand]
        for n, c in LOOKUP.items():
            if len(n) > 3 and re.search(r"\b" + re.escape(n) + r"\b", t): return c
        if t2 in STATES: return "USA"
        m = re.match(r"^([A-Z]{2})\b", tok.strip())
        if m and m.group(1) in ABBR: return "USA"
        if re.search(r"\b(" + "|".join(ABBR) + r")\s+\d{5}", tok): return "USA"
    low = first.lower()
    for n, c in LOOKUP.items():
        if len(n) > 3 and re.search(r"\b" + re.escape(n) + r"\b", low): return c
    for s in STATES:
        if re.search(r"\b" + re.escape(s) + r"\b", low): return "USA"
    for n, c in CITY.items():
        if n in low: return c
    return None


def first_affiliation(rec):
    affs = rec["affs"]
    if affs and affs[0]: return affs[0][0]
    return next((x[0] for x in affs if x), "")


def read_manual(name):
    path = os.path.join(MAN, name)
    return {r["PMID"]: r for r in csv.DictReader(open(path, encoding="utf-8"))} if os.path.exists(path) else {}


# ---------------------------------------------------------------- OpenAlex journal figures
def openalex(pmids):
    def get(u): return json.loads(http(u))
    w = {}
    for i in range(0, len(pmids), 50):
        d = get("https://api.openalex.org/works?per-page=100&select=ids,primary_location&filter=pmid:" + "|".join(pmids[i:i + 50]))
        for x in d["results"]:
            s = (x.get("primary_location") or {}).get("source") or {}
            w[x["ids"].get("pmid", "").rsplit("/", 1)[-1]] = (s.get("id") or "").rsplit("/", 1)[-1]
        time.sleep(0.3)
    sids = sorted({v for v in w.values() if v}); S = {}
    for i in range(0, len(sids), 50):
        d = get("https://api.openalex.org/sources?per-page=100&select=id,display_name,type,summary_stats,counts_by_year&filter=openalex:" + "|".join(sids[i:i + 50]))
        for x in d["results"]:
            cy = {str(c["year"]): c["works_count"] for c in x["counts_by_year"]}
            S[x["id"].rsplit("/", 1)[-1]] = dict(name=x["display_name"], type=x.get("type"), rate=(x["summary_stats"].get("2yr_mean_citedness") or 0),
                                                 h=x["summary_stats"].get("h_index") or 0, works={str(y): cy.get(str(y), 0) for y in JOURNAL_OPEN_YEARS})
        time.sleep(0.3)
    return {"date": datetime.date.today().isoformat(), "work_source": w, "sources": S}


def journal_cut(src):
    return (src and src["type"] == "journal" and all(src["works"].get(str(y), 0) > 0 for y in JOURNAL_OPEN_YEARS)
            and src["rate"] < JOURNAL_MAX_RATE and src["h"] < JOURNAL_MAX_HINDEX)


# ---------------------------------------------------------------- Main
def main():
    pm = cached("pubmed.json", pubmed_fetch); recs = pm["recs"]; log = collections.OrderedDict()
    log["PubMed search date"] = pm["date"]
    S = set(recs); log["1-2a. apoE in title and an amyloid term"] = len(S)
    S = {p for p in S if AMY_RE.search(recs[p]["title"]) or len(AMY_RE.findall(recs[p]["abstract"])) >= MIN_ABSTRACT_MENTIONS}
    log["2b. amyloid in title or three times in abstract"] = len(S)

    def is_review(p): return bool(set(recs[p]["pt"]) & REVIEW_TYPES)
    def people_only(p):
        m = set(recs[p]["mesh"]); return "Humans" in m and "Animals" not in m and bool(m & AGE_TAGS) and not (m & LAB_TAGS) and not is_review(p)
    S = {p for p in S if not people_only(p)}; log["3. not a study of people only"] = len(S)
    S = {p for p in S if (recs[p]["lang"] or ["eng"])[0] == "eng" and "Preprint" not in recs[p]["pt"]}; log["4. English, not a preprint"] = len(S)
    S = {p for p in S if not (set(recs[p]["pt"]) & DROP_TYPES)}; log["5. not comment, editorial, news or erratum"] = len(S)
    S = {p for p in S if "Retracted Publication" not in recs[p]["pt"] and not recs[p]["title"].lower().startswith("retraction")}
    log["6. not retracted"] = len(S)

    man_c = read_manual("country_manual.csv"); country = {}; unresolved = []
    for p in S:
        aff = first_affiliation(recs[p])
        c = man_c[p]["Country"] if p in man_c else (parse_country(aff) if aff else "No affiliation in PubMed")
        if not c: c = "Unresolved"; unresolved.append(p)
        country[p] = c

    def row(p, **extra):
        r = recs[p]
        d = collections.OrderedDict([("PMID", p), ("First author", r["first"]), ("Year", r["year"]), ("Journal", r["journal"]), ("Title", r["title"]),
            ("Type", "Review" if is_review(p) else "Research article"), ("First-author country", country[p]),
            ("First-author affiliation", first_affiliation(r)), ("PubMed link", "https://pubmed.ncbi.nlm.nih.gov/%s/" % p)])
        d.update(extra); return d

    def write(name, rows):
        rows = sorted(rows, key=lambda r: (r["Year"], int(r["PMID"])))
        with open(os.path.join(DATA, name), "w", newline="", encoding="utf-8-sig") as fh:
            if rows:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    out = {p for p in S if country[p] in EXCLUDED_COUNTRIES}
    write("excluded_country.csv", [row(p) for p in out]); S -= out; log["9. first author not in an excluded country"] = len(S)

    oa = cached("openalex.json", lambda: openalex(sorted(S, key=int))); log["OpenAlex lookup date"] = oa["date"]
    src = lambda p: oa["sources"].get(oa["work_source"].get(p) or "")
    out = {p for p in S if journal_cut(src(p))}
    write("excluded_journal.csv", [row(p, **{"Journal citation rate": round(src(p)["rate"], 2), "Journal h-index": src(p)["h"]}) for p in out])
    S -= out; log["10. journal not low-rated"] = len(S)

    man_n = read_manual("not_peer_reviewed_manual.csv"); reason = {}
    for p in S:
        r = recs[p]
        if p in man_n: reason[p] = man_n[p]["Reason"]
        elif re.search("suppl", r["vol"] + " " + r["issue"], re.I) and re.match(r"e\d", r["pages"]) and len(r["abstract"]) < 4000 and r["journal"] == "Alzheimers Dement":
            reason[p] = "Conference abstract (journal supplement)"
    write("excluded_not_peer_reviewed.csv", [row(p, **{"Reason removed": reason[p]}) for p in reason])
    S -= set(reason); log["11. not a conference abstract, proceedings chapter, reply or newsletter"] = len(S)

    write("candidates.csv", [row(p) for p in S])
    json.dump([{"pmid": p, "year": recs[p]["year"], "journal": recs[p]["journal"], "title": recs[p]["title"], "abstract": recs[p]["abstract"],
                "type": "Review" if is_review(p) else "Research article"} for p in sorted(S, key=int)],
              open(os.path.join(DATA, "candidates_abstracts.json"), "w"), ensure_ascii=False, indent=1)
    log["Reviews in the final list"] = sum(is_review(p) for p in S); log["Countries unresolved"] = len(unresolved)
    json.dump(log, open(os.path.join(DATA, "run_log.json"), "w"), indent=1)
    for k, v in log.items(): print("%-72s %s" % (k, v))
    if unresolved: print("Add these to manual/country_manual.csv:", ", ".join(unresolved))


if __name__ == "__main__":
    main()

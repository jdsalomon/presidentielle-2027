"""Niveau de preuve d'une source de vérification, d'après son URL (partagé par les scripts de vérification).

- officielle : administration, Parlement, juridictions, statistique publique, organisations internationales ;
- institut : centres de recherche, revues et dépôts de recherche publiée, instituts d'évaluation et think tanks ;
- presse ou autre : presse, encyclopédies, sites privés.
"""
import re

OFFICIEL = re.compile(r"(gouv\.fr|insee\.fr|senat\.fr|assemblee-nationale\.fr|ccomptes\.fr|europa\.eu|oecd\.org|banque-france\.fr|"
                      r"legifrance|hcfp\.fr|cor-retraites\.fr|urssaf\.fr|ameli\.fr|caf\.fr|imf\.org|worldbank\.org|who\.int|ademe\.fr|"
                      r"rte-france\.com|cre\.fr|santepubliquefrance\.fr|has-sante\.fr|ansm\.sante\.fr|ofpra|ofii\.fr|unedic\.org|"
                      r"securite-sociale\.fr|conseil-constitutionnel\.fr|conseil-etat\.fr|vie-publique\.fr|service-public\.fr|"
                      r"francetravail\.(fr|org)|cnav\.fr|agirc-arrco\.fr|un\.org|iea\.org|ined\.fr|inserm\.fr|anses\.fr|"
                      r"cour-de-cassation\.fr|elysee\.fr|data\.gouv\.fr|ecb\.europa|bis\.org|aft\.gouv|caissedesdepots\.fr|"
                      r"cnil\.fr|defenseurdesdroits\.fr|arcep\.fr|arcom\.fr|cnaf\.fr|msa\.fr|cnsa\.fr|atih\.sante\.fr|"
                      # droit européen et international, administrations et statistiques étrangères
                      r"coe\.int|echr|ilo\.org|unhcr\.org|iom\.int|\.gov\b|\.gov\.|gov\.uk|admin\.ch|bund\.de|bundestag\.de|"
                      r"bundesverfassungsgericht|destatis\.de|regeringen\.se|riksdagen\.se|scb\.se|ft\.dk|dst\.dk|"
                      r"government\.nl|rijksoverheid\.nl|cbs\.nl|istat\.it|ine\.es|boe\.es|lamoncloa\.gob\.es|"
                      r"parlament\.|belgium\.be|fgov\.be|ssb\.no|regjeringen\.no|stat\.fi|valtioneuvosto\.fi|statistik\.at)")
INSTITUT = re.compile(r"(ofce|ipp\.eu|fipeco|cae-eco|cepii|institutmontaigne|i4ce|rexecode|ifrap|observatoire-immigration|"
                      r"tnova|fondapol|jean-jaures|iddri|ires-fr|sciencespo|cnrs\.fr|hal\.science|ifri\.org|iris-france|"
                      r"bruegel|iep\.unibocconi|cee-recherche|cepremap|ifo\.de|eudebtmap|strategie\.gouv|irdes\.fr|"
                      r"crest\.science|parisschoolofeconomics|psemail|tresor\.economie|"
                      # recherche publiée et instituts étrangers
                      r"nber\.org|cepr\.org|iza\.org|ssrn\.com|sciencedirect|jstor\.org|cairn\.info|wiley\.com|springer|"
                      r"oup\.com|cambridge\.org|aeaweb\.org|repec|brookings\.edu|piie\.com|rand\.org|migrationpolicy\.org|"
                      r"ifs\.org\.uk|diw\.de|iwkoeln\.de|wifo\.ac\.at|econstor|voxeu|lse\.ac\.uk|ox\.ac\.uk|"
                      r"chathamhouse|carnegie|swp-berlin|cer\.eu|epc\.eu|jacquesdelors|robert-schuman)")

def niveau(url):
    if OFFICIEL.search(url or ""):
        return "officielle"
    if INSTITUT.search(url or ""):
        return "institut"
    return "presse ou autre"

def preuve(sources):
    """Meilleur niveau parmi une liste de sources {url, …}."""
    niveaux = {niveau(s.get("url", "")) for s in sources or [] if s.get("url")}
    for n in ("officielle", "institut", "presse ou autre"):
        if n in niveaux:
            return n
    return "aucune"

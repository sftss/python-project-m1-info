"""TD 3-4 : construction d'un corpus Hacker News + Arxiv, sauvegarde et stats"""
import json, os, urllib.request, xmltodict
from html import unescape
from urllib.parse import urlencode
from Corpus import Corpus
from Document import Document

THEMATIQUE = "climate"
NB_DOCS = 50
FICHIER_CORPUS = "corpus.csv"

def charger_hackernews(corpus):
    """Ajoute au corpus les stories Hacker News (API JSON)"""
    params = urlencode({"query": THEMATIQUE, "tags": "story", "hitsPerPage": NB_DOCS})
    with urllib.request.urlopen(f"https://hn.algolia.com/api/v1/search?{params}") as reponse:
        hits = json.load(reponse)["hits"]
    for hit in hits:
        # story_text est absent pour les posts qui ne sont qu'un lien => on prend le titre
        texte = hit.get("story_text") or hit.get("title") or ""
        auteur = hit.get("author") or ""
        doc = Document(
            titre=hit.get("title") or "",
            auteur=auteur,
            date=hit.get("created_at"),
            url=hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}",
            texte=unescape(texte.replace("<p>", " ")),
            origine="hackernews",
        )
        corpus.add(doc, [auteur] if auteur else [])


def charger_arxiv(corpus):
    """Ajoute au corpus les articles Arxiv (API XML)"""
    params = urlencode({"search_query": f"all:{THEMATIQUE}", "start": 0, "max_results": NB_DOCS})
    with urllib.request.urlopen(f"https://export.arxiv.org/api/query?{params}") as reponse:
        entries = xmltodict.parse(reponse.read())["feed"].get("entry", [])
    if isinstance(entries, dict):  # un seul résultat => dict au lieu d'une liste
        entries = [entries]
    for entry in entries:
        auteurs = entry.get("author", [])
        if isinstance(auteurs, dict):  # un seul auteur => dict au lieu d'une liste
            auteurs = [auteurs]
        noms = [a["name"] for a in auteurs]
        doc = Document(
            titre=" ".join(entry["title"].split()),
            auteur=", ".join(noms),
            date=entry.get("published"),
            url=entry["id"],
            texte=entry["summary"].replace("\n", " "),
            origine="arxiv",
        )
        corpus.add(doc, noms)


def stats_auteur(corpus, nom):
    """Affiche le nb de documents et la taille moyenne des documents d'un auteur."""
    if nom not in corpus.authors:
        print(f"Auteur inconnu : {nom!r}")
        return
    docs = list(corpus.authors[nom].production.values())
    moy_mots = sum(len(d.texte.split()) for d in docs) / len(docs)
    moy_car = sum(len(d.texte) for d in docs) / len(docs)
    print(f"{nom} : {len(docs)} document(s), {moy_mots:.1f} mots et {moy_car:.1f} caractères en moyenne")


corpus = Corpus(THEMATIQUE)
# interroge les APIs que la première fois, ensuite on relit le fichier
if os.path.exists(FICHIER_CORPUS):
    corpus.load(FICHIER_CORPUS)
else:
    charger_hackernews(corpus)
    charger_arxiv(corpus)
    corpus.save(FICHIER_CORPUS)

print(repr(corpus))

# nb de mots et de phrases par document, en ignorant les textes de moins de 20 caractères
docs = [d for d in corpus.id2doc.values() if len(d.texte) >= 20]
print(f"{corpus.ndoc - len(docs)} document(s) de moins de 20 caractères ignoré(s)")
for d in docs[:5]:
    print(f"- {d.titre[:50]} : {len(d.texte.split(' '))} mots, {len(d.texte.split('.'))} phrases")

chaine = " ".join(d.texte for d in docs)
print(f"Corpus concaténé : {len(chaine)} caractères")

print("\n5 documents les plus récents :")
corpus.afficher_par_date(5)
print("\n5 premiers titres (ordre alphabétique) :")
corpus.afficher_par_titre(5)

print()
stats_auteur(corpus, input("Nom de l'auteur : ").strip())

"""TD 3 à 7 : corpus Hacker News + Arxiv, sauvegarde, stats, héritage et moteur de recherche"""
import json, os, urllib.request, xmltodict
from html import unescape
from urllib.parse import urlencode
from Corpus import Corpus
from DocumentFactory import DocumentFactory
from SearchEngine import SearchEngine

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
        doc = DocumentFactory.create_document(
            "HackerNews",
            titre=hit.get("title") or "",
            auteur=auteur,
            date=hit.get("created_at"),
            url=hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}",
            texte=unescape(texte.replace("<p>", " ")),
            nb_commentaires=hit.get("num_comments") or 0,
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
        doc = DocumentFactory.create_document(
            "Arxiv",
            titre=" ".join(entry["title"].split()),
            auteur=noms[0] if noms else "",
            date=entry.get("published"),
            url=entry["id"],
            texte=entry["summary"].replace("\n", " "),
            co_auteurs=noms[1:],
        )
        corpus.add(doc, noms)


def stats_auteur(corpus, nom):
    """Affiche le nb de documents et la taille moyenne des documents d'un auteur."""
    if nom not in corpus.authors:
        print(f"Auteur inconnu : {nom!r}")
        return
    aut = corpus.authors[nom]
    print(f"{nom} : {aut.ndoc} document(s), {aut.taille_moyenne():.1f} mots en moyenne")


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

# ---- TD5 ----
# 4.1 : corpus est un singleton, on récupère toujours le même objet
print("\nSingleton :", Corpus("autre nom") is corpus)

# 3.2 : chaque document connaît sa source via getType()
nb_par_type = {}
exemples = {} # un document de chaque type
for d in corpus.id2doc.values():
    nb_par_type[d.getType()] = nb_par_type.get(d.getType(), 0) + 1
    exemples.setdefault(d.getType(), d)
print("Documents par source :", nb_par_type)

# __str__ propre à chaque classe fille (polymorphisme)
for d in exemples.values():
    print(d)

print()
stats_auteur(corpus, input("Nom de l'auteur : ").strip())

# ---- TD6 ----
# test de la fonction search()
passages = corpus.search("climate")
print(f"\n{len(passages)} passage(s) pour 'climate' avec search :")
for p in passages[:5]:
    print("  ...", p, "...")

# test de la fonction search() avec un mot qui n'est pas dans le corpus
print(corpus.search("un chat"))

# test de la fonction concorde()
print(corpus.concorde("climate", 30))

# test stats
corpus.stats(10)

# TD7
# les matrices sont construites à la création du moteur
moteur = SearchEngine(corpus)
print(f"\nMoteur de recherche : {len(moteur.vocab)} mots dans le vocabulaire")

# recherche tant que l'utilisateur entre des mots-clefs (en anglais comme le corpus)
while True:
    requete = input("\nMots-clefs (entrée pour quitter) : ").strip()
    if requete == "":
        break
    resultats = moteur.search(requete, 5)
    if resultats.empty:
        print("Aucun document")
    else:
        print(resultats[["id", "score", "source", "titre"]].to_string(index=False, max_colwidth=70))

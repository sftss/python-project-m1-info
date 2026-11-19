import json
import html
import urllib.request
import urllib.parse
from datetime import datetime

import xmltodict

from Document import Document, DocumentFactory, HackerNewsDocument, ArxivDocument
from Author import Author
from corpus import Corpus

theme = "climate"

id2doc = {}
id2aut = {} 
compteur = 0


def ajouter_document(doc):
    global compteur
    id2doc[compteur] = doc
    compteur += 1

    # TD 4 2.3
    # if nouvel auteur, on crée un objet Author pour lui
    if doc.auteur not in id2aut:
        id2aut[doc.auteur] = Author(doc.auteur, 0, [])
    id2aut[doc.auteur].add(doc)


### Hacker News

url_hn = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(
    {"query": theme, "tags": "story", "hitsPerPage": 50})

with urllib.request.urlopen(url_hn) as reponse:
    hits = json.load(reponse)["hits"]

for hit in hits:
    texte = hit.get("story_text") or hit.get("title", "")
    texte = html.unescape(texte).replace("<p>", " ").strip()

    titre = hit["title"]
    auteur = hit["author"]
    date = datetime.strptime(hit["created_at"][:19], "%Y-%m-%dT%H:%M:%S")
    url = hit.get("url")
    nb_commentaires = hit.get("num_comments") or 0

    ajouter_document(DocumentFactory.create_document("HackerNews", titre, auteur, date, url, texte, nb_commentaires=nb_commentaires))


### arXiv

url_arxiv = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
    {"search_query": "all:" + theme, "start": 0, "max_results": 50})

with urllib.request.urlopen(url_arxiv) as reponse:
    d_arxiv = xmltodict.parse(reponse.read())


entrees = d_arxiv["feed"].get("entry", [])
if isinstance(entrees, dict):
    entrees = [entrees]

for entree in entrees:
    titre = entree["title"].replace("\n", " ").strip()

    # TD4 2.3 
    # on garde le premier si plusieurs auteurs
    auteurs = entree["author"]
    if isinstance(auteurs, list):
        auteur = auteurs[0]["name"]
    else:
        auteur = auteurs["name"]

    date = datetime.strptime(entree["published"][:19], "%Y-%m-%dT%H:%M:%S")
    url = entree["id"]
    texte = entree["summary"].replace("\n", " ").strip()
    co_auteurs = [a["name"] for a in auteurs[1:]] if isinstance(auteurs, list) else []

    ajouter_document(DocumentFactory.create_document("Arxiv", titre, auteur, date, url, texte, co_auteurs=co_auteurs))

print ("\n#####################################################################")
print ("Corpus :")
print ("#####################################################################\n")

print("Nombre de documents :", len(id2doc))
print("Nombre d'auteurs    :", len(id2aut))

print ("\n#####################################################################")
print ("Exemple de document et d'auteur :")
print ("#####################################################################\n")

print("\nExemple de document :", id2doc[0])
print("Exemple d'auteur    :", id2aut[id2doc[0].auteur])

### TD4 3.4 : sauvegarde puis rechargement du corpus
print ("\n#####################################################################")
print ("Sauvegarde et rechargement du corpus :")
print ("#####################################################################\n")

corpus = Corpus(theme, id2aut, id2doc, len(id2doc), len(id2aut))
corpus.save("corpus.csv")

corpus_charge = type(corpus).load("corpus.csv", nom=theme)
print("\nCorpus sauvegardé :", corpus)
print("Corpus rechargé :", corpus_charge)

print ("\n#####################################################################")
print ("Input un auteur pour afficher le nombre de documents et leur taille moyennne :")
print ("#####################################################################\n")

print(list(id2aut.keys())[:10])
nom = input("\nNom de l'auteur : ")

if nom in id2aut:
    aut = id2aut[nom]
    print("Nombre de documents :", aut.ndoc)
    print("Taille moyenne      :", round(aut.taille_moyenne(), 1), "mots")
else:
    print("Auteur inconnu.")

print ("\n#####################################################################")
print ("Documents du corpus :")
print ("#####################################################################\n")

for doc in corpus.id2doc.values():
    print(doc.getType(), ":", doc.titre)

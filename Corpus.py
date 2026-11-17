import json, pandas as pd
from datetime import datetime, timezone

from Author import Author
from Document import Document


def _cle_date(doc):
    """Clé de tri sur la date"""
    d = doc.date
    if not isinstance(d, datetime):
        return datetime.min.replace(tzinfo=timezone.utc)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


class Corpus:
    def __init__(self, nom):
        self.nom = nom
        self.authors = {} # nom de l'auteur => Author
        self.id2doc = {} # id => Document
        self.ndoc = 0 # nb documents
        self.naut = 0 # nb auteurs

    def add(self, doc, noms_auteurs):
        """Ajoute un document (id généré) et le rattache à ses auteurs"""
        id_doc = self.ndoc
        self.id2doc[id_doc] = doc
        self.ndoc += 1
        for nom in noms_auteurs:
            if nom not in self.authors: # auteur inconnu => nouvelle instance
                self.authors[nom] = Author(nom)
                self.naut += 1
            self.authors[nom].add(id_doc, doc)
        return id_doc

    def afficher_par_date(self, n=10):
        """Affiche les n documents les plus récents"""
        docs = sorted(self.id2doc.items(), key=lambda kv: _cle_date(kv[1]), reverse=True)
        for id_doc, doc in docs[:n]:
            print(f"[{id_doc}] {doc.date} | {doc.titre}")

    def afficher_par_titre(self, n=10):
        """Affiche les n premiers documents par ordre alphabétique"""
        docs = sorted(self.id2doc.items(), key=lambda kv: kv[1].titre.lower())
        for id_doc, doc in docs[:n]:
            print(f"[{id_doc}] {doc.titre} | {doc.date}")

    def save(self, fichier):
        """Enregistre corpus dans un fichier CSV (tabulation) via un DataFrame"""
        auteurs_par_doc = {i: [] for i in self.id2doc}
        for nom, aut in self.authors.items():
            for id_doc in aut.production:
                auteurs_par_doc[id_doc].append(nom)

        df = pd.DataFrame({
            "id": list(self.id2doc.keys()),
            "titre": [d.titre for d in self.id2doc.values()],
            "auteur": [d.auteur for d in self.id2doc.values()],
            "auteurs": [json.dumps(auteurs_par_doc[i], ensure_ascii=False) for i in self.id2doc],
            "date": [d.date.isoformat() if isinstance(d.date, datetime) else (d.date or "")
                     for d in self.id2doc.values()],
            "url": [d.url for d in self.id2doc.values()],
            "texte": [d.texte for d in self.id2doc.values()],
            "origine": [d.origine for d in self.id2doc.values()],
        })
        df.to_csv(fichier, sep="\t", index=False)

    def load(self, fichier):
        """Remplace le contenu du corpus par celui d'un fichier écrit par save()"""
        df = pd.read_csv(fichier, sep="\t", dtype=str, keep_default_na=False)
        self.authors, self.id2doc, self.ndoc, self.naut = {}, {}, 0, 0
        for _, ligne in df.sort_values("id", key=lambda s: s.astype(int)).iterrows():
            doc = Document(
                titre=ligne["titre"],
                auteur=ligne["auteur"],
                date=ligne["date"] or None,
                url=ligne["url"],
                texte=ligne["texte"],
                origine=ligne["origine"],
            )
            self.add(doc, json.loads(ligne["auteurs"]))

    def __repr__(self):
        return (
            f"Corpus {self.nom!r} : {self.ndoc} documents, {self.naut} auteurs\n"
            f"Premiers titres : " + " ; ".join(d.titre[:40] for d in list(self.id2doc.values())[:3]))

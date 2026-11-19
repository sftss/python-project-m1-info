import pandas as pd

from Document import Document
from Author import Author


def singleton(cls):
    instances = [None]

    def wrapper(*args, **kwargs):
        if instances[0] is None:
            instances[0] = cls(*args, **kwargs)
        return instances[0]

    return wrapper

@singleton
class Corpus:
    def __init__(self, nom, authors, id2doc, ndoc, naut):
        self.nom = nom
        self.authors = authors
        self.id2doc = id2doc
        self.ndoc = ndoc
        self.naut = naut

    def display(self):
        print(f"Nom du corpus: {self.nom}")
        print(f"Le dictionnaire des auteurs: {self.authors}")
        print(f"Le dictionnaire des documents: {self.id2doc}")
        print(f"Nombre de documents: {self.ndoc}")
        print(f"Nombre d'auteurs: {self.naut}")

    # afficher les éléments du corpus triés selon la date et le titre. nb doc en paramètre
    def afficher(self, nb_doc):
        docs_tries = sorted(self.id2doc.values(), key=lambda doc: (doc.date, doc.titre))
        for doc in docs_tries[:nb_doc]:
            doc.display()

    def __str__(self):
        return f"Corpus: {self.nom}, {self.ndoc} documents, {self.naut} auteurs"


    #  faire le 3.3 et 3.4 du TD4
        # TD4 3.3 : sauvegarde du corpus en passant par un DataFrame
    def save(self, chemin):
        lignes = []
        for id, doc in self.id2doc.items():
            lignes.append({"id": id, "titre": doc.titre, "auteur": doc.auteur,
                           "date": doc.date, "url": doc.url, "texte": doc.texte})
        df = pd.DataFrame(lignes)
        df.to_csv(chemin, index=False)

    @classmethod
    def load(cls, chemin, nom="corpus"):
        # on relit le DataFrame et on reconstruit les documents et les auteurs
        df = pd.read_csv(chemin, parse_dates=["date"], keep_default_na=False)
        id2doc = {}
        id2aut = {}
        for _, ligne in df.iterrows():
            url = ligne["url"] or None
            doc = Document(ligne["titre"], ligne["auteur"], ligne["date"].to_pydatetime(), url, ligne["texte"])
            id2doc[int(ligne["id"])] = doc

            if doc.auteur not in id2aut:
                id2aut[doc.auteur] = Author(doc.auteur, 0, [])
            id2aut[doc.auteur].add(doc)

        return cls(nom, id2aut, id2doc, len(id2doc), len(id2aut))


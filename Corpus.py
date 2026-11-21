import json, pandas as pd
from datetime import datetime, timezone

from Author import Author
from DocumentFactory import DocumentFactory


def _cle_date(doc):
    """Clé de tri sur la date"""
    d = doc.date
    if not isinstance(d, datetime):
        return datetime.min.replace(tzinfo=timezone.utc)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


class Corpus:
    """Ensemble des documents et des auteurs
    TD5 4.1 : patron Singleton, Corpus(...) renvoie la même instance"""

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialise = False
        return cls._instance

    def __init__(self, nom):
        if self._initialise: # déjà construit => on ne réinitialise pas
            return
        self._initialise = True
        self.nom = nom
        self.authors = {} # nom de l'auteur => Author
        self.id2doc = {} # id => Document
        self.ndoc = 0 # nb documents
        self.naut = 0 # nb auteurs

    def add(self, doc, noms_auteurs):
        """Ajoute un document (id généré) et le rattache à ses auteurs
        TD5 3.1 : marche avec n'importe quelle classe fille de Document"""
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
            print(f"[{id_doc}] ({doc.getType()}) {doc.date} | {doc.titre}")

    def afficher_par_titre(self, n=10):
        """Affiche les n premiers documents par ordre alphabétique"""
        docs = sorted(self.id2doc.items(), key=lambda kv: kv[1].titre.lower())
        for id_doc, doc in docs[:n]:
            print(f"[{id_doc}] ({doc.getType()}) {doc.titre} | {doc.date}")

    def save(self, fichier):
        """Enregistre corpus dans un CSV via un DataFrame"""
        auteurs_par_doc = {i: [] for i in self.id2doc}
        for nom, aut in self.authors.items():
            for id_doc in aut.production:
                auteurs_par_doc[id_doc].append(nom)

        lignes = []
        for id_doc, d in self.id2doc.items():
            ligne = {
                "id": id_doc,
                "type": d.getType(),
                "titre": d.titre,
                "auteur": d.auteur,
                "auteurs": json.dumps(auteurs_par_doc[id_doc], ensure_ascii=False),
                "date": d.date.isoformat() if isinstance(d.date, datetime) else d.date,
                "url": d.url,
                "texte": d.texte,
                "nb_commentaires": "",
                "co_auteurs": "",
            }
            # champ propre à la classe fille, l'autre reste vide
            if d.getType() == "HackerNews":
                ligne["nb_commentaires"] = d.get_nb_commentaires()
            else:
                ligne["co_auteurs"] = json.dumps(d.get_co_auteurs(), ensure_ascii=False)
            lignes.append(ligne)
        pd.DataFrame(lignes).to_csv(fichier, sep="\t", index=False)

    def load(self, fichier):
        """Remplace le contenu du corpus par celui d'un fichier écrit par save()
        Les documents sont recréés par la factory à partir de la colonne type"""
        df = pd.read_csv(fichier, sep="\t", dtype=str, keep_default_na=False)
        self.authors, self.id2doc, self.ndoc, self.naut = {}, {}, 0, 0
        for _, ligne in df.iterrows():
            # champ propre à la classe fille
            if ligne["type"] == "HackerNews":
                champs = {"nb_commentaires": int(ligne["nb_commentaires"])}
            else:
                champs = {"co_auteurs": json.loads(ligne["co_auteurs"])}
            doc = DocumentFactory.create_document(ligne["type"], ligne["titre"], ligne["auteur"],
                                                  ligne["date"], ligne["url"], ligne["texte"], **champs)
            self.add(doc, json.loads(ligne["auteurs"]))

    def __repr__(self):
        return (
            f"Corpus {self.nom!r} : {self.ndoc} documents, {self.naut} auteurs\n"
            f"Premiers titres : " + " ; ".join(d.titre[:40] for d in list(self.id2doc.values())[:3]))

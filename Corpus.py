import json, pandas as pd
from datetime import datetime, timezone
import re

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
    _chaine_de_caractères = None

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
        # je vide la _chaine_de_caractères pour forcer éviter que search ne prenne pas en compte les nouveaux documents
        # j'ai été obligé de mettre type(self) car self. modifie l'attribut de l'instance et pas celui de la classe donc search voyait pas la modification
        type(self)._chaine_de_caractères = None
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


    def _get_chaine_de_caractères(self):
        """ Vu qu'on a besoin de la _chaine_de_caractères pour search et concorde autant le faire dans une seule fonction """
        if type(self)._chaine_de_caractères is None:
            # je crée la _chaine_de_caractères à partir de tous les textes des documents du corpus
            chaine = " ".join(doc.texte for doc in self.id2doc.values())
            # pour éviter les espaces multiples, sub les remplace par un seul espace
            type(self)._chaine_de_caractères = re.sub(r"\s+", " ", chaine)
        return type(self)._chaine_de_caractères

    def search(self, pattern):
        """ Retourne les passages des documents contenant le mot-clef entré en paramètre en untilisant _chaine_de_caractères"""
        # je récupère la _chaine_de_caractères
        chaine = self._get_chaine_de_caractères()

        # je cherche seulement le mot-clef : si je mettais le contexte dans l'expression, il "consommerait" le texte
        # et les occurrences proches (moins de 30 caractères) ne seraient pas trouvées
        regex = re.compile(r"\b" + re.escape(pattern) + r"\b", re.IGNORECASE)
        # pour chaque occurrence, je découpe le passage (30 caractères de chaque côté) avec les indices
        resultats = [chaine[max(0, m.start() - 30):m.end() + 30] for m in regex.finditer(chaine)]
        return resultats

    def concorde(self, expression, taille_contexte):
        """ Construit un concordancier pour une expression donnée """

        chaine = self._get_chaine_de_caractères()

        # l'expression est une vraie expression régulière (ex : "projets?") ; (?:...) la regroupe pour que \b s'applique à toute l'expression
        # comme pour search, le contexte n'est pas dans l'expression pour ne pas masquer les occurrences proches
        regex = re.compile(r"\b(?:" + expression + r")\b", re.IGNORECASE)
        resultats = []
        for m in regex.finditer(chaine):
            # je découpe le contexte gauche et le contexte droit avec les indices du motif trouvé
            gauche = chaine[max(0, m.start() - taille_contexte):m.start()]
            droit = chaine[m.end():m.end() + taille_contexte]
            resultats.append((gauche, m.group(0), droit))
        tab_resultat = pd.DataFrame(resultats, columns=["Contexte Gauche", "Motif trouvé", "Contexte Droit"])
        return tab_resultat

    @staticmethod
    def supprimer_balises(texte):
        """Prend une chaîne de caractères et supprime toutes les balises HTML"""

        # une balise html commence par <, se poursuit par une suite de caractères qui ne sont pas >, et se termine par le caractère >
        chaine = re.sub(r"<[^>]+>", " ", texte)
        return chaine

    @staticmethod
    def nettoyer_texte(texte):
        """Prend une chaîne de caractères en entrée et lui applique une chaîne de traitements"""
        # supprime les balises HTML
        texte = Corpus.supprimer_balises(texte)
        # met le texte en minuscules
        texte = texte.lower()
        # remplace les passages à la ligne par un espace
        texte = texte.replace("\n", " ")
        # remplace les ponctuations et les chiffres à l'aide d'expressions régulières appropriées
        texte = re.sub(r"[^a-z\s]", " ", texte)
        # .strip supprime les espaces en début et fin de chaîne
        return texte.strip()

    def stats(self, n):
        """Affiche le nombre de mots différents dans le corpus et les n mots les plus fréquents (n en paramètre)"""
        nb_docs = {}
        count = {}

        for doc in self.id2doc.values():
            texte = self.nettoyer_texte(doc.texte)
            mots = re.split(r"\s+", texte)
            for mot in mots:
                count[mot] = count.get(mot, 0) + 1
            for mot in set(mots):
                nb_docs[mot] = nb_docs.get(mot, 0) + 1
        #  pour pas avoir "" comme mot dans le vocabulaire
        count.pop("", None)
        nb_docs.pop("", None)

        freq = pd.DataFrame(list(count.items()), columns=[ "mot", "term frequency"])
        freq["document frequency"] = freq["mot"].map(nb_docs)

        # je trie ici pour que le tableau retourné soit déjà classé par term frequency décroissante
        freq = freq.sort_values(by="term frequency", ascending=False)

        print(f"Nombre de mots différents dans le corpus : {len(count)}")
        print(freq.head(n))
        # je retourne le tableau freq pour pouvoir le réutiliser (ex : freq.sort_values("document frequency"))
        return freq

    # !!!!!!!!!!!!!!!!!!!! TD9 A SUPPRIMER PLUS TARD !!!!!!!!!!!!!!!!!!!!
    @staticmethod
    def _periode(date, periode):
        """Transforme une date en étiquette péiodique"""
        if periode == 'annee': return str(date.year)
        if periode == 'trimestre': return f"{date.year}-T{(date.month - 1) // 3 + 1}"
        # par défaut => le mois au format "2016-09" 
        return date.stfrtime("%Y-%m")

    def evolution_mots(self, mots, periode='mois'):
        """Compte les occurences d'un mots ou d'une liste de mot par péiode"""

        # on accepte "economy" ou ["economy", "jobs"]
        if isinstance(mots, str):
            mots = [mots]
        # on nettoie les mots comme les textes, pour qu'ils soient comparables
        mots = [self.nettoyer_texte(m) for m in mots if self.nettoyer_texte(m)]

        lignes = []
        for doc in self.id2doc.values():
            # ignore doc sans date
            if not isinstance(doc.date, datetime): continue
            tokens = re.split(r"\s+", self.nettoyer_texte(doc.texte))

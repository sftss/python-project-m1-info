from datetime import datetime


class Document:
    """Classe mère"""

    def __init__(self, titre, auteur, date, url, texte, origine="", type=""):
        self.titre = titre
        self.auteur = auteur
        self.date = self._to_datetime(date)
        self.url = url
        self.texte = texte
        self.origine = origine
        self.type = type # TD5 3.2 renseignée par les classes filles

    @staticmethod
    def _to_datetime(date):
        if isinstance(date, str) and date:
            try:
                return datetime.fromisoformat(date.replace("Z", "+00:00"))
            except ValueError:
                return date
        return date

    def afficher(self):
        print(f"Titre  : {self.titre}")
        print(f"Auteur : {self.auteur}")
        print(f"Date   : {self.date}")
        print(f"URL    : {self.url}")
        print(f"Origine: {self.origine}")
        print(f"Texte  : {self.texte}")

    def __str__(self):
        return f"{self.titre}, par {self.auteur}"


class HackerNewsDocument(Document):
    """TD5 partie 1 : Hacker News avec nombre de commentaires"""

    def __init__(self, titre, auteur, date, url, texte, nb_commentaires=0):
        super().__init__(titre, auteur, date, url, texte, origine="hackernews", type="HackerNews")
        self.nb_commentaires = nb_commentaires

    def getType(self):
        return self.type

    def get_nb_commentaires(self):
        return self.nb_commentaires

    def set_nb_commentaires(self, nb_commentaires):
        self.nb_commentaires = nb_commentaires

    def __str__(self):
        return f"[HackerNews] {self.titre}, par {self.auteur} - {self.nb_commentaires} commentaire(s)"


class ArxivDocument(Document):
    """TD5 partie 2 : Arxiv, auteur = 1er auteur, les autres sont co-auteurs"""

    def __init__(self, titre, auteur, date, url, texte, co_auteurs=None):
        super().__init__(titre, auteur, date, url, texte, origine="arxiv", type="Arxiv")
        self.co_auteurs = list(co_auteurs) if co_auteurs else []

    def getType(self):
        return self.type

    def get_co_auteurs(self):
        return self.co_auteurs

    def set_co_auteurs(self, co_auteurs):
        self.co_auteurs = list(co_auteurs)

    def add_co_auteur(self, nom):
        if nom not in self.co_auteurs:
            self.co_auteurs.append(nom)

    def __str__(self):
        co = ", ".join(self.co_auteurs) if self.co_auteurs else "aucun"
        return f"[Arxiv] {self.titre}, par {self.auteur} - co-auteurs : {co}"

from datetime import datetime

class Document:
    def __init__(self, titre, auteur, date, url, texte, origine=""):
        self.titre = titre
        self.auteur = auteur
        self.date = self._to_datetime(date)
        self.url = url
        self.texte = texte
        self.origine = origine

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
        return self.titre
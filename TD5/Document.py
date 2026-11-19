class Document:
    def __init__(self, titre, auteur, date, url, texte, type=""):
        self.titre = titre
        self.auteur = auteur
        self.date = date
        self.url = url
        self.texte = texte
        self.type = type

    def display(self):
        print(f"Titre du document: {self.titre}")
        print(f"Auteur du document: {self.auteur}")
        print(f"Date de publication: {self.date}")
        print(f"URL: {self.url}")
        print(f"Texte du document: {self.texte}")

    def __str__(self):
        return f"{self.titre}, par {self.auteur}"

class HackerNewsDocument(Document):
    def __init__(self, titre, auteur, date, url, texte, nb_commentaires):
        super().__init__(titre, auteur, date, url, texte, "HackerNews")
        self.nb_commentaires = nb_commentaires

    def getType(self):
        return self.type

    def get_nb_commentaires(self):
        return self.nb_commentaires

    def set_nb_commentaires(self, nb_commentaires):
        self.nb_commentaires = nb_commentaires

    def __str__(self):
        return f"HackerNewsDocument : {self.titre}, par {self.auteur}, {self.nb_commentaires} commentaires"

class ArxivDocument(Document):
    def __init__(self, titre, auteur, date, url, texte, co_auteurs):
        super().__init__(titre, auteur, date, url, texte, "Arxiv")
        self.co_auteurs = co_auteurs

    def getType(self):
        return self.type

    def get_co_auteurs(self):
        return self.co_auteurs

    def set_co_auteurs(self, co_auteurs):
        self.co_auteurs = co_auteurs

    def __str__(self):
        return f"ArxivDocument : {self.titre}, par {self.auteur}, co-auteurs : {', '.join(self.co_auteurs) if self.co_auteurs else 'aucun'}"


class DocumentFactory:
    @staticmethod
    def create_document(type_document, titre, auteur, date, url, texte, **kwargs):
        if type_document == "HackerNews":
            return HackerNewsDocument(titre, auteur, date, url, texte, kwargs.get("nb_commentaires", 0))
        elif type_document == "Arxiv":
            return ArxivDocument(titre, auteur, date, url, texte, kwargs.get("co_auteurs", []))
        else:
            raise ValueError(f"Type de document inconnu : {type_document}")
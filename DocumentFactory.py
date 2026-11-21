from Document import HackerNewsDocument, ArxivDocument


class DocumentFactory:
    """TD5 4.2 : patron Factory, crée le bon type de document selon la source"""

    _classes = {
        "hackernews": HackerNewsDocument,
        "arxiv": ArxivDocument,
    }

    @staticmethod
    def create_document(type_document, titre, auteur, date, url, texte, **kwargs):
        # kwargs = champs propres à la classe fille (nb_commentaires, co_auteurs)
        classe = DocumentFactory._classes.get(str(type_document).lower())
        if classe is None:
            raise ValueError(f"Type de document inconnu : {type_document!r}")
        return classe(titre, auteur, date, url, texte, **kwargs)

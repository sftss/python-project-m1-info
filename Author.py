class Author:
    def __init__(self, name):
        self.name = name
        self.ndoc = 0 # nb de documents
        self.production = {} # id => Document

    def add(self, id_doc, doc):
        if id_doc not in self.production:
            self.production[id_doc] = doc
            self.ndoc += 1

    def taille_moyenne(self):
        """Nombre moyen de mots par document de l'auteur"""
        if self.ndoc == 0:
            return 0
        return sum(len(d.texte.split()) for d in self.production.values()) / self.ndoc

    def __str__(self):
        titres = "\n".join(f"  - [{i}] {d.titre}" for i, d in self.production.items())
        return f"Auteur : {self.name} ({self.ndoc} document(s))\n{titres}"
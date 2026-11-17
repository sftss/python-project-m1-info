class Author:
    def __init__(self, name):
        self.name = name
        self.ndoc = 0 # nombre de documents
        self.production = {} # id -> Document

    def add(self, id_doc, doc):
        if id_doc not in self.production:
            self.production[id_doc] = doc
            self.ndoc += 1

    def __str__(self):
        titres = "\n".join(f"  - [{i}] {d.titre}" for i, d in self.production.items())
        return f"Auteur : {self.name} ({self.ndoc} document(s))\n{titres}"
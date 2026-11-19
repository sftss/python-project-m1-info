class Author:
    def __init__(self, name, ndoc, production):
        self.name = name
        self.ndoc = ndoc
        self.production = production

    def display(self):
        print(f"Nom: {self.name}")
        print(f"Nombre de documents: {self.ndoc}")
        print(f"Dictionaires des documents écrits par l'auteur: {self.production}")

    # add pour alimenter l'attribut production avec les documents d'un auteur.

    def add(self, doc):
        self.production.append(doc)
        self.ndoc += 1

    def __str__(self):
        return f"{self.name}, {self.ndoc} documents"
    
    def taille_moyenne(self):
        if self.ndoc == 0:
            return 0
        total = 0
        for doc in self.production:
            total += len(doc.texte.split())
        return total / self.ndoc

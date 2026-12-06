# Moteur de recherche (projet Python M1 INFO)

Construction et analyse d'un corpus de documents de Hacker News et d'Arxiv sur la thématique `climate`

État actuel : TD 7 (version v2)

## Installation et exécution

```bash
pip install -r requirements.txt
python main.py
```

Au premier lancement, `main.py` interroge les APIs puis enregistre le corpus dans `corpus.csv`.
Aux lancements suivants, le corpus est relu depuis ce fichier, sans appel réseau.
Supprimez `corpus.csv` pour retélécharger les données.

## Fichiers

| Fichier | Rôle |
|---|---|
| `Document.py` | classe mère `Document` + classes filles `HackerNewsDocument` et `ArxivDocument` |
| `DocumentFactory.py` | patron Factory : crée le bon type de document selon la source |
| `Author.py` | un auteur et sa production (`id -> Document`) |
| `Corpus.py` | ensemble des documents et des auteurs (Singleton), tris, `save` / `load` en CSV |
| `SearchEngine.py` | moteur de recherche : vocabulaire, matrices TF et TFxIDF, recherche par mots-clefs |
| `main.py` | acquisition Hacker News + Arxiv, stats (TD 3), stats d'un auteur, démos TD 5 à 7 |
| `corpus.csv` | données sauvegardées |

- Document.py, Author.py, Corpus.py : TD 3 & 4, complétés au TD 5 (héritage, Singleton)
- DocumentFactory.py : TD 5
- main.py : reprend le code du notebook TD 3 & 4, plus une partie TD 5
- corpus.csv : dans le dépôt, avec le type de chaque document, le nb de commentaires (Hacker News) et les co-auteurs (Arxiv).

## TD 5 : héritage et patrons de conception

- `HackerNewsDocument` ajoute le nombre de commentaires (`num_comments` de l'API), `ArxivDocument` les co-auteurs (le 1er auteur reste dans `auteur`).
- `type` est un champ de `Document`, renseigné par les classes filles et lu via `getType()`.
- `Corpus.add` n'a pas changé : grâce au polymorphisme il accepte les deux types de documents.
- `Corpus` est un Singleton (via `__new__`) : `Corpus("x") is Corpus("y")` vaut `True`.
- `DocumentFactory.create_document("Arxiv", ...)` est utilisé par `main.py` et par `Corpus.load`.

## TD 7 : moteur de recherche

- `SearchEngine(corpus)` construit `vocab`, `mat_TF` et `mat_TFxIDF` (matrices creuses `scipy`), sans `scikit-learn`.
- Chaque document est indexé sur son titre et son texte (une seule fois s'ils sont identiques).
- `search(mots_clefs, nb_documents)` classe les documents par similarité cosinus (TFxIDF) et retourne un `DataFrame`.
- L'IDF est lissé (`log((1+N)/(1+df)) + 1`) m^eme si un mot présent dans tous les documents comme `climate` aurait un poids de 0 et la requête ne trouverait rien.
- Le corpus étant en anglais, les requêtes doivent l'être aussi. Les chiffres et les lettres accentuées sont retirés par `nettoyer_texte`.

## Versions (tags Git)

Le rendu demande trois versions, marquées par des tags :

- `v1` : TD 3 à 5 (socle de base)
- `v2` : TD 3 à 7 (moteur de recherche)
- `v3` : TD 3 à 10 (interface et extension)

Pour créer un tag une fois la version commitée :

```bash
git tag -a v1 -m "v1 : TD 3 à 5"
git push origin v1
```

Commandes :

```bash
git tag                  # lister les tags
git checkout v1          # revenir au code d'une version
git tag -d v1            # supprimer un tag en local (si erreur)
git push origin :v1      # supprimer ce tag sur GitHub
```

Sur GitHub, les tags sont dans l'onglet "Releases / Tags" du dépôt et peuvent être téléchargé en .zip.

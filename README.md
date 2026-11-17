# Moteur de recherche (projet Python M1 INFO)

Construction et analyse d'un corpus de documents de Hacker News et d'Arxiv sur la thématique `climate`

⚠️⚠️⚠️ ÉTAT ACTUELLE : TD 3 et 4 (acquisition, classes, sauvegarde et chargement)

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
| `Document.py` | un document (titre, auteur, date, url, texte, origine) |
| `Author.py` | un auteur et sa production (`id -> Document`) |
| `Corpus.py` | ensemble des documents et des auteurs, tris, `save` / `load` en CSV |
| `main.py` | acquisition Hacker News + Arxiv, stat (TD 3), stat d'un auteur |
| `corpus.csv` | données sauvegardées (tabulation) |

- Document.py, Author.py, Corpus.py : copiés tels quels depuis TD34
- main.py : reprend le code du notebook TD34
- corpus.csv : dans le dépôt.

## Versions (tags Git) - A FAIRE PLUS TARD EN FIN DE SÉANCE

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

Sur GitHub, les tags apparaissent dans l'onglet "Releases / Tags" du dépôt et chacun peut être téléchargé en archive .zip.

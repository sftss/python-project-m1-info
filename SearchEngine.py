import numpy as np, pandas as pd
from scipy import sparse
from scipy.sparse.linalg import norm
from tqdm.auto import tqdm

from Corpus import Corpus


class SearchEngine:
    """TD7 : moteur de recherche avc mots-clefs sur Corpus"""

    def __init__(self, corpus):
        self.corpus = corpus
        # la ligne i des matrices correspond au document d'id self.ids[i]
        self.ids = list(corpus.id2doc.keys())
        # je découpe les documents une seule fois, pour le vocabulaire et la matrice
        mots_par_doc = []
        for id_doc in self.ids:
            mots_par_doc.append(self._mots_du_document(corpus.id2doc[id_doc]))

        # construction des matrices
        self.vocab = self._construire_vocab(mots_par_doc)
        self.mat_TF = self._construire_mat_TF(mots_par_doc)
        self._completer_vocab()
        self.idf = self._calculer_idf()
        self.mat_TFxIDF = self.mat_TF.multiply(self.idf).tocsr()

    def _decouper(self, texte):
        """Même nettoyage pour les documents et pour la requête"""
        return Corpus.nettoyer_texte(texte).split()

    def _mots_du_document(self, doc):
        """Mots du titre et du texte d'un document"""
        mots_titre = self._decouper(doc.titre)
        mots_texte = self._decouper(doc.texte)
        # post Hacker News qui n'est qu'un lien => je ne le compte pas deux fois
        if mots_titre == mots_texte:
            return mots_texte
        return mots_titre + mots_texte

    def _construire_vocab(self, mots_par_doc):
        """1.1 => dictionnaire des mots, sans doublons et triés par ordre alphabétique"""
        mots_uniques = set()
        for mots in mots_par_doc:
            mots_uniques.update(mots)

        vocab = {}
        for identifiant, mot in enumerate(sorted(mots_uniques)):
            vocab[mot] = {"id": identifiant}
        return vocab

    def _construire_mat_TF(self, mots_par_doc):
        """1.2 => matrice creuse Documents x Mots avec le nombre d'occurrences"""
        lignes, colonnes, valeurs = [], [], []
        # TD8 2.3 : compteur pour suivre la construction de la matrice Documents x Termes
        for i, mots in enumerate(tqdm(mots_par_doc, desc="Matrice Documents x Termes")):
            count = {}
            for mot in mots:
                count[mot] = count.get(mot, 0) + 1
            # garde que les mots présents dans le document
            for mot, nb in count.items():
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(nb)
        taille = (len(mots_par_doc), len(self.vocab))
        return sparse.csr_matrix((valeurs, (lignes, colonnes)), shape=taille)

    def _completer_vocab(self):
        """1.3 => nombre total d'occurr et nombre de documents contenant chaque mot"""
        # somme de chaque colonne
        occurrences = np.asarray(self.mat_TF.sum(axis=0)).ravel()
        # nombre de cases non nulles de chaque colonne
        nb_documents = self.mat_TF.getnnz(axis=0)
        for infos in self.vocab.values():
            infos["occurrences"] = int(occurrences[infos["id"]])
            infos["nb_documents"] = int(nb_documents[infos["id"]])

    def _calculer_idf(self):
        """1.4 => idf lissé = log((1 + nb de documents) / (1 + nb de documents contenant le mot)) + 1"""
        # J'avais climate dans tous les documents, donc je ne trouvais rien avec la requête "climate" parce que du coup idf = 0 pour ce mot. J'ai ajouté le +1 pour que ça marche même si le mot est dans tous les documents.
        idf = np.zeros(len(self.vocab))
        for infos in self.vocab.values():
            idf[infos["id"]] = np.log((1 + len(self.ids)) / (1 + infos["nb_documents"])) + 1
        return idf

    def _vecteur_requete(self, mots_clefs):
        """Transforme la requête en vecteur sur le vocabulaire, les mots inconnus sont ignorés"""
        vecteur = np.zeros(len(self.vocab))
        for mot in self._decouper(mots_clefs):
            if mot in self.vocab:
                vecteur[self.vocab[mot]["id"]] += 1
        # même pondération que les documents
        return vecteur * self.idf

    def _similarites(self, vecteur):
        """Cosinus entre le vecteur requête et tous les documents"""
        produits = self.mat_TFxIDF @ vecteur
        denominateurs = norm(self.mat_TFxIDF, axis=1) * np.linalg.norm(vecteur)
        scores = np.zeros(len(self.ids))
        for i in range(len(self.ids)):
            # évite la division par zéro (document vide ou aucun mot connu dans la requête)
            if denominateurs[i] > 0:
                scores[i] = produits[i] / denominateurs[i]
        return scores

    def search(self, mots_clefs, nb_documents):
        """Retourne un DataFrame des documents les plus proches de la requête"""
        scores = self._similarites(self._vecteur_requete(mots_clefs))
        # indices des documents, du meilleur score au moins bon
        ordre = sorted(range(len(self.ids)), key=lambda i: scores[i], reverse=True)

        resultats = []
        for i in ordre[:nb_documents]:
            # un score nul veut dire qu'aucun mot de la requête n'est dans le document
            if scores[i] == 0:
                break
            doc = self.corpus.id2doc[self.ids[i]]
            resultats.append((self.ids[i], scores[i], doc.getType(), doc.titre, doc.auteur, doc.date, doc.url))
        colonnes = ["id", "score", "source", "titre", "auteur", "date", "url"]
        return pd.DataFrame(resultats, columns=colonnes)

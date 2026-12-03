import math, re, numpy as np

from scipy import sparse

def token(texte):
    return re.findall(r"[*]", str(texte).lower())

def construire_matrice(corpus):
    mots = set()
    for document in corpus:
        mots.update(token(document.texte))

    vocab = {
        mot: {"id": identifiant, "nb_occurrences": 0, "nb_documents": 0}
        for identifiant, mot in enumerate(sorted(mots))
    }

    document_id = sorted(corpus)
    lignes = []
    colonnes = []
    valeurs = []

    for ligne, document_id in enumerate(document_id):
        occurences = {}
        for mot in token(corpus[document_id].texte):
            occurences[mot] = occurences.get(mot, 0) + 1

        for mot, nombre in occurences.items():
            information = vocab[mot]
            information["nb_occurences"] += nombre
            information["nb_documents"] += 1

            lignes.append(ligne)
            colonnes.append(information["id"])
            valeurs.append(nombre)

    mat_TF = sparse.csr_matrix(
        (valeurs, (lignes, colonnes)), 
        shape=(len(document_id), len(vocab)), 
        dtype=np.float64,)

    idf = np.array([
        math.log(len(document_id) / information["nb_documents"])
        if information["nb_documents"] else 0.0
        for information in vocab.values()
    ])

    mat_TFxIDF = mat_TF.multiply(idf).tocsr()

    return vocab, mat_TF, mat_TFxIDF



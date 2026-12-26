# Customer & Retail Analytics

[Comparateur interactif](https://aayloukou.github.io/customer-retail-analytics/#comparison) · [English summary](https://aayloukou.github.io/customer-retail-analytics/en.html) · [Calculs exécutés](analysis.ipynb)

### Ventes nettes à mois comparable

Janvier à novembre uniquement. Décembre 2011 est incomplet. Les avoirs sont déduits des ventes de marchandises. Comparer les volumes de commandes et le panier moyen avant d’attribuer une hausse à la fidélisation.

Lancer `python3 render.py` depuis la racine pour régénérer les deux pages à partir des résultats enregistrés. Le module `comparison.py` contrôle les agrégats et calcule les écarts avant publication. Le bouton Imprimer / PDF utilise le navigateur.

[Rapport interactif](https://aayloukou.github.io/customer-retail-analytics/) · [Notebook de lecture](analysis.ipynb) · [Contrôles](quality.json)

Sur 39 516 factures de vente, les ventes nettes de marchandises atteignent 18,93 M£. Les 10 % d’acheteurs identifiés les plus importants représentent 63,9 % des ventes brutes identifiées. Les résultats décrivent un vendeur britannique de cadeaux de décembre 2009 à décembre 2011.

## Décisions à tester

- Réactivation de 1 123 acheteurs ayant déjà passé au moins trois commandes et n’ayant plus acheté depuis au moins 90 jours. Mesurer le réachat à 30 jours contre un groupe témoin aléatoire.
- Tester la mise en avant de produits complémentaires. Suivre la valeur nette du panier et les avoirs.
- Pour le revenu à 90 jours, préférer sur cette fenêtre l’extrapolation simple (413,35 £ d’erreur absolue moyenne) à la forêt aléatoire (458,35 £). Ne pas assimiler le revenu à une marge ou à une valeur vie complète.

## Reproduction

Dans un environnement virtuel Python 3.12 depuis la racine du dépôt :

    python -m pip install -r requirements.txt
    python prepare.py
    python analyse.py
    python render.py

Le dernier script peut aussi fonctionner seul avec la bibliothèque standard et les deux fichiers JSON. Ne charger que le fichier clean.pkl issu de votre propre exécution. Le workflow vérifie les calculs et conserve les agrégats. Comparer l’empreinte de l’archive à quality.json et revoir les interprétations avant de changer de source ou de période.

Les deux feuilles sont dédoublonnées sur les huit champs disponibles. Les ventes et les avoirs sont séparés. Les analyses par client excluent les identifiants absents. RFM utilise le temps écoulé, la fréquence et les achats bruts. La segmentation descriptive au 10 décembre est indépendante du test prédictif de septembre. Les cohortes excluent le mois final incomplet. Les associations sont calculées sur les paniers binaires puis évaluées sur une période ultérieure.

## Attribution

Chen, D. (2012). [Online Retail II](https://doi.org/10.24432/C5CG6D). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Données adaptées, filtrées et agrégées par le projet. Aucun identifiant individuel dans les résultats publiés.

Axel Loukou

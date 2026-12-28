# TechStore

**Boutique en ligne de produits informatiques**

TechStore relie le parcours d’achat au suivi des stocks. Le client compare les produits, prépare son panier et passe commande. Le gestionnaire retrouve la commande dans son tableau de bord et peut suivre les articles à réapprovisionner.

> [!NOTE]
> Le paiement par carte est simulé. Aucun débit bancaire n’est effectué. Utilisez uniquement des données fictives.

## Du catalogue à la commande

| Étape | Fonctionnement |
| --- | --- |
| Catalogue | Recherche, filtre par marque ou catégorie, tri et pagination. |
| Sélection | Le panier et les favoris sont conservés en session. |
| Livraison | Pour un panier non vide, les frais sont de **49 DH** en dessous de **1 500 DH** et gratuits à partir de ce seuil. |
| Validation | Django vérifie les quantités, enregistre la commande et réduit le stock dans une même transaction. |
| Suivi | Le client connecté consulte son historique. Le personnel gère les commandes, le catalogue et les messages. |

## Installation locale

Avec Git et Python 3.12, exécutez ces commandes dans PowerShell sur une base vierge.

```powershell
git clone https://github.com/jarouismain-crypto/TechStore-Ecommerce.git
cd TechStore-Ecommerce
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Ouvrez [localhost:8000](http://127.0.0.1:8000/). Pour relancer le serveur, seule la dernière commande est nécessaire.

**Alternative sous Windows** — Après le clonage, lancez une fois `INSTALLER_WINDOWS.bat`, puis `LANCER_TECHSTORE.bat`. Ces scripts utilisent leur propre environnement `venv`.

### Accès de démonstration

| Espace | Identifiant | Mot de passe |
| --- | --- | --- |
| [Tableau de bord](http://127.0.0.1:8000/dashboard/) | `admin` | `admin123` |
| [Compte client](http://127.0.0.1:8000/connexion/) | `client` | `client123` |

> [!WARNING]
> Réservez `seed_demo` à une base de test. Chaque exécution réinitialise les mots de passe des comptes de démonstration. Les réglages du dépôt sont prévus pour le développement local.

## Tester un achat

1. Connectez-vous avec le compte client et ouvrez le [catalogue](http://127.0.0.1:8000/produits/). Choisissez un article disponible.
2. Dans le [panier](http://127.0.0.1:8000/panier/), ajustez la quantité et vérifiez le calcul des frais de livraison.
3. Choisissez le paiement à la livraison et validez la commande. Retrouvez sa référence dans [Mes commandes](http://127.0.0.1:8000/mes-commandes/).
4. Dans une fenêtre privée, connectez-vous avec le compte administrateur. Recherchez la référence dans [Commandes](http://127.0.0.1:8000/dashboard/commandes/) et vérifiez le stock du produit.

## Architecture

- [Panier](store/cart.py) — gestion des sessions, calcul du sous-total, des frais et du total.
- [Modèles Django](store/models.py) — catalogue, profils clients, commandes et lignes de commande dans SQLite.
- [Vues](store/views.py) — recherche, validation des achats et indicateurs du tableau de bord.
- [Gabarits](templates/) et [ressources](static/) — HTML, CSS, JavaScript et illustrations SVG locales.
- [Données de démonstration](store/management/commands/seed_demo.py) — création des comptes et du catalogue de test.

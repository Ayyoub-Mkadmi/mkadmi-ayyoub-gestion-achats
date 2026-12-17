# Guide de démonstration et de recette

## Préparation

Utiliser une société de démonstration isolée, trois comptes distincts et une série réservée. Vérifier que la date de travail autorise la comptabilisation, que le stock de démonstration ne requiert pas de suivi par lot et que le magasin choisi autorise une réception directe. Valider les deux références sur la fiche article et fournisseur. Ne pas importer le CSV dans NAV, il illustre des états calculés.

## Scénario de six minutes

| Durée | Action et preuve à l’écran |
|---|---|
| 0:00–0:40 | Expliquer le risque de commande non autorisée. Montrer le rôle connecté et les indicateurs. |
| 0:40–1:35 | Employé → Nouvelle demande. Fournisseur 10000, article 1000, quantité 1 puis 2, prix 125, justification « Pièces pour atelier ». Enregistrer et soumettre. Montrer 250 HT. |
| 1:35–2:30 | Responsable → Examiner. Comparer la référence avec Approvals et décider une seule fois. Préparer une seconde demande refusée pour illustrer le motif. |
| 2:30–3:20 | Acheteur → Achats et réception → Créer la commande. Relever OrderNo. Ouvrir Purchase Orders dans NAV et contrôler Your Reference et la ligne. |
| 3:20–4:35 | Dans NAV, indiquer Qty. to Receive = 1, Post → Receive. Vérifier que la clôture échoue. Comptabiliser le solde puis actualiser et clôturer. |
| 4:35–5:25 | Montrer le journal de notification, une relance préparée à l’avance et le report 50100. |
| 5:25–6:00 | Actualiser le tableau de bord en précisant sa source. Expliquer le contrôle des rôles et les limites. |

Les flux planifiés peuvent prendre plus de temps que la vidéo. Préparer des demandes distinctes et les identifier explicitement. Enregistrer uniquement après recette, masquer comptes et notifications privées. Ne jamais présenter des résultats du CSV comme des écritures NAV.

## Matrice de recette à exécuter en laboratoire

| ID | Manipulation | Résultat attendu |
|---|---|---|
| T01 | Créer, modifier, relire et supprimer un brouillon | Numéro unique, disparition après suppression |
| T02 | Soumettre sans motif ou avec quantité nulle | Refus NAV |
| T03 | Demandeur modifiant le montant directement | Refus API |
| T04 | Ouvrir avec un autre demandeur | Demande invisible |
| T05 | Refus sans motif puis avec motif | Seul le second aboutit |
| T06 | Deux décisions sur la même version | Une réussite, un conflit |
| T07 | Commander une demande refusée | Aucune commande créée |
| T08 | Commander deux fois | Une seule référence NAV |
| T09 | Réceptionner 1 sur 2 puis 2 sur 2 | Clôture bloquée puis acceptée |
| T10 | Relancer deux fois le même jour | Une clé et un envoi après succès |
| T11 | Interrompre la connexion dans le bac à sable | Catch, avis d’échec et historique en échec |
| T12 | Ouvrir une ligne terminale | Aucune modification ni suppression |
| T13 | Contrôler le rapport avec deux responsables | Encours limité au filtre |
| T14 | Ouvrir le WSDL et appeler Browse | Contrat SOAP et données OData accessibles aux seuls comptes autorisés |

Conserver pour chaque essai la date, la référence fictive, le résultat observé et une capture expurgée. Ces cas ne sont pas des preuves d’exécution.

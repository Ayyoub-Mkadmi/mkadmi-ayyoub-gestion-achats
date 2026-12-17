# Cahier des charges et conception

## Besoin

Le service de maintenance fictif Atlas reçoit par courriel des demandes d’articles. Une demande peut être transmise deux fois, rester sans réponse ou être considérée comme livrée dès la commande. L’objectif est de relier le besoin, la décision, la commande et la preuve de réception. L’indicateur prioritaire est le montant en attente au-delà de deux jours calendaires.

## Périmètre et critères d’acceptation

| Réf. | Acteur | Résultat vérifiable |
|---|---|---|
| F1 | Employé | Créer une ligne, la retrouver, la modifier puis la supprimer avant soumission. |
| F2 | Employé | Soumettre un article et un fournisseur actifs avec justification et valeur positive en devise locale. |
| F3 | Responsable | Voir les demandes affectées. Accepter ou motiver un refus. Interdire l’auto-approbation. |
| F4 | Acheteur | Obtenir une commande NAV unique avec référence à la demande approuvée. |
| F5 | Acheteur | Comptabiliser dans NAV, refuser la clôture partielle puis valider le solde reçu. |
| F6 | Suivi | Notifier la décision, relancer les retards et totaliser l’encours par responsable. |

Une demande représente une ligne d’achat, en unité d’achat par défaut, prix HT en devise locale. Hors périmètre figurent les appels d’offres, les devises multiples, les retours ultérieurs et le paiement. Le responsable est déterminé à la création. Un refus est définitif. Une correction requiert une nouvelle demande.

## Cas d’utilisation

```mermaid
flowchart LR
 E[Employé] --> A([Gérer ses brouillons])
 E --> B([Soumettre])
 M[Responsable] --> C([Décider])
 C -. refus .-> D([Motiver])
 P[Acheteur] --> F([Créer la commande])
 P --> G([Réceptionner dans NAV])
 P --> H([Clôturer])
 H -. contrôle .-> I([Lire les réceptions enregistrées])
 S[Service de suivi] --> J([Notifier et relancer])
```

## Diagramme d’activité par rôle

```mermaid
flowchart TD
 subgraph Employé
 A[Brouillon] --> B{Données valides ?}
 B -- Non --> A
 B -- Oui --> C[En attente]
 end
 subgraph Responsable
 C --> D{Décision}
 D -- Refus motivé --> R[Rejetée]
 D -- Accord --> E[Approuvée]
 end
 subgraph Acheteur
 E --> F[Commande standard NAV]
 F --> G[Comptabiliser la réception]
 G --> H{Quantité reçue suffisante ?}
 H -- Non --> G
 H -- Oui --> I[Terminée]
 end
 C -. après échéance .-> J[Relance au responsable]
 J -.-> C
 R -.-> N[Avis au demandeur]
 E -.-> N
```

## Modèle UML

```mermaid
classDiagram
 class SPActor {
   Code50 Login
   Option Profile
   Code50 ManagerId
   Boolean Enabled
 }
 class SPRequest {
   Code20 RequestId
   Code50 OwnerId
   Code50 ManagerId
   Code20 VendorNo
   Code20 ItemNo
   Decimal Qty
   Decimal UnitCost
   Decimal Amount
   Option Stage
   Date DueOn
   Code20 OrderNo
 }
 SPActor "1" --> "*" SPRequest : crée
 SPActor "1" --> "*" SPRequest : décide
 SPRequest "*" --> "1" Vendor
 SPRequest "*" --> "1" Item
 SPRequest "1" --> "0..1" PurchaseHeader
 PurchaseHeader "1" --> "1..*" PurchaseLine
 PurchaseLine "1" --> "0..*" PurchRcptLine
```

## Intégrité et reprise

NAV attribue la série et recalcule le montant arrondi au centime. Les champs commerciaux sont figés après soumission. L’API refuse les propriétés non autorisées et transmet la version ETag. Une modification concurrente doit entraîner une relecture, jamais un écrasement. Le journal SharePoint dédoublonne les passages réussis des flux. Garder le numéro de demande pour rapprocher les incidents et l’historique des flux. En cas de création de commande interrompue, consulter OrderNo et Your Reference avant toute reprise.

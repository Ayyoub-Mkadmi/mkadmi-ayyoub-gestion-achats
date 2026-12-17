# Pilotage des demandes

Dans Desktop créer un paramètre texte CheminCSV vers tests/scenarios.csv. Créer une requête vide Demandes puis coller Demandes.pq dans l’éditeur avancé. Pour les données de TP connectées remplacer la source CSV et la promotion des en-têtes par Entetes = OData.Feed(URLService, null, [Implementation="2.0"]) avec l’URL de SPRequests, authentification Windows en lecture seule. Vérifier les types et limiter le jeu aux colonnes du CSV.

Créer séparément les mesures suivantes.

```dax
Demandes totales = COUNTROWS(Demandes)
Engagements = CALCULATE(SUM(Demandes[Amount]), Demandes[Stage] IN {"Ordered","Completed"})
En attente = CALCULATE(SUM(Demandes[Amount]), Demandes[Stage] = "PendingApproval")
Retards = COUNTROWS(FILTER(Demandes, Demandes[Stage] = "PendingApproval" && NOT ISBLANK(Demandes[DueOn]) && Demandes[DueOn] < TODAY())) + 0
Taux de refus = DIVIDE(CALCULATE([Demandes totales], Demandes[Stage] = "Rejected"), CALCULATE([Demandes totales], Demandes[Stage] IN {"Rejected","Approved","Ordered","Completed"}))
```

En haut disposer les cartes total, engagements, en attente et retards. Au centre utiliser un histogramme par Stage et une matrice par ManagerId. En bas afficher les lignes en retard avec RequestId, DueOn et Amount. Ajouter un segment CreatedOn. Contrôle sur les six exemples au 17 décembre 2026, sans filtre, 6 demandes, 480 engagés, 240 en attente, 1 retard et 25 % de refus parmi quatre décisions. Ce dossier ne contient pas de PBIX.
## Projet fourni

Ouvrir SmartProcure.pbip dans Power BI Desktop et actualiser les données. Le modèle contient une copie fictive du CSV incorporée par build.py. Les cinq cartes, les deux graphiques et la table sont décrits en PBIR. Les instructions ci-dessus permettent de reconstruire ou adapter le tableau de bord avec un segment de date. Les schémas PBIR ont été contrôlés. Les cinq cartes ont été vérifiées dans Desktop après actualisation le 17 décembre 2026. Voir docs/powerbi.png.


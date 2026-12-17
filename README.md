# SmartProcure

**Gestion des demandes d’achat et automatisation du circuit d’approbation**  
Projet individuel ERP • Ayyoub Mkadmi • Dynamics NAV 2018 UK

Une demande conserve sa référence depuis le brouillon jusqu’au rapprochement avec les réceptions de la commande fournisseur. Le projet utilise uniquement des données métier fictives.

[Rapport PDF](rapport/SmartProcure.pdf) · [Soutenance PowerPoint](presentation/SmartProcure.pptx) · [Diapositives PDF](presentation/SmartProcure.pdf) · [Guide utilisateur](docs/guide.md) · [Suivi](docs/suivi.md) · [Recette et reprise](docs/recette-integration.md)

## État de la recette du 17 décembre 2026

| Composant | Vérification effectuée | Reste à faire |
|---|---|---|
| NAV 2018 | Extension AL 11 installée dans CRONUS UK Ltd., série SP-REQ, cinq ensembles de permissions, page et état ouverts | Compiler le texte C/AL au laboratoire. L’installation actuelle refuse File Import Text et File Export Text avec le code 18023703. |
| Services | SPRequests publié, OData V4 et WSDL SOAP HTTP 200. Création, lecture, modification, suppression et soumission exécutées par OData | Vérifier trois identités réelles de test. |
| Connecteur | Passerelle en ligne, visible depuis le tenant. Connecteur configuré en mode gateway vers localhost:5081 | Lier les connexions individuelles et vérifier Browse depuis le cloud. |
| Power Apps | Sept écrans et 53 contrôles. [Paquet Canvas](powerapps/SmartProcure.msapp) importé puis réexporté à l’identique | Ajouter la connexion NAV dans Studio, contrôler les formules et tester sur mobile. |
| Power Automate | [Solution](powerautomate/SmartProcureFlows.zip) importée avec les identifiants du tenant. Trois flux présents et arrêtés | Lier les connexions, tester et exporter la solution. |
| Power BI | Projet PBIP actualisé dans Desktop sur six lignes fictives. Cinq valeurs vérifiées. | L’actualisation connectée à NAV est facultative. |

Le module Microsoft.PowerApps.PowerShell confirme un environnement par défaut et les autorisations de création d’applications, de flux, de connecteurs personnalisés et de passerelles. La restriction concerne la création d’un nouvel environnement Developer. La passerelle est enregistrée. Le test authentifié depuis le cloud reste à effectuer. Le circuit complet et la vidéo restent à réaliser après la recette multi-utilisateur.

## Architecture cible

```mermaid
flowchart LR
 A[Canvas] --> C[Connecteur SmartProcure]
 F[Power Automate] --> C
 F --> J[Journal SharePoint]
 F --> M[Approvals et Outlook]
 C --> G[Passerelle locale]
 G --> B[API locale 127.0.0.1]
 B -->|OData V4| P[Page NAV 50100]
 P --> T[SP Request]
 T --> R[SP Rules]
 R --> H[Commande et lignes NAV]
 H --> L[Réceptions enregistrées]
 D[CSV fictif] --> BI[Power BI Desktop]
 P -. option .-> BI
```

Les flèches décrivent la conception. La recette a atteint NAV par OData depuis PowerShell et le client de test Python. Les connexions du service cloud restent à établir. Voir le [cahier des charges, diagramme d’activité et modèle UML](docs/conception.md).

## Démonstration locale déjà disponible

Depuis la racine du dépôt dans Windows PowerShell, avec le compte NAV du TP, utiliser ces commandes pour ouvrir la liste et le rapport. Aucun redéploiement n’est nécessaire sur le poste installé.

```powershell
Start-Process 'dynamicsnav://localhost:7046/DynamicsNAV110/CRONUS%20UK%20Ltd./runpage?page=50100'
Start-Process 'dynamicsnav://localhost:7046/DynamicsNAV110/CRONUS%20UK%20Ltd./runreport?report=50100'
powershell -NoProfile -File tests/NavSmoke.ps1
```

Ajouter -WriteDraft pour créer, modifier puis supprimer un brouillon de contrôle. Le test consomme un numéro. DA000002 est restée en attente pour illustrer le rapport. Le passage direct à Approved et l’approbation par l’employé ont été refusés. Pour Power BI ouvrir [SmartProcure.pbip](powerbi/SmartProcure.pbip), puis choisir Actualiser.

## Installation sur un autre poste

1. [NAV](nav/README.md) — choisir C/AL ou extension NAV 2018, configurer la série, publier la page et affecter les autorisations.
2. [API et passerelle](bridge/README.md) — associer les identités de test, vérifier la liaison locale et connecter les profils.
3. [Power Apps](powerapps/README.md) — ouvrir le paquet, ajouter le connecteur, vérifier les expressions et publier après recette.
4. [Power Automate](powerautomate/README.md) — lier les trois flux au connecteur, à Approvals, SharePoint et Outlook.
5. [Power BI](powerbi/README.md) — vérifier les mesures sur le CSV avant toute connexion à NAV.

| Profil | Exemple fictif | Action |
|---|---|---|
| Employé | LAB\\EMMA | Gérer ses brouillons et soumettre |
| Responsable | LAB\\MARC | Décider sur les demandes affectées |
| Acheteur | LAB\\INES | Commander, réceptionner et clôturer |
| Suivi | LAB\\SUIVI | Consultation et relance |

Ces noms illustrent les rôles. Le poste local utilise son unique utilisateur NAV existant pour l’employé. Les profils fictifs du responsable et de l’acheteur n’ouvrent aucune session Windows. Les rattacher à des identités de laboratoire distinctes et contrôler les filtres de lecture avant tout partage.

## Vérification et preuves

Avec Python 3.10+, installer bridge/requirements.txt et PyYAML puis lancer `python -m unittest discover -s tests -p "*.py"`. Les 17 tests Python incluent 144 combinaisons rôle, état initial et cible. Les [cas de recette](docs/guide.md) précisent les vérifications fonctionnelles restantes.

**Page 50100 ouverte avant la première saisie**

![Page SP Requests dans NAV](docs/nav.png)

**État 50100 exécuté après soumission**

![Résultat de l’état dans NAV](docs/report.png)

**Commande NAV 106024 et réceptions 107037 et 107038 dans SP QA**

Le scénario automatisé a vérifié le refus, la création de commande, le blocage après une unité et la clôture après la seconde. Les profils sont simulés sous une seule identité dans une société isolée. Consulter les [résultats et procédures de test](tests/README.md).

![Deux réceptions standard dans NAV](docs/reception.png)

**Power BI Desktop sur le jeu autonome de six demandes**

![Tableau de bord après actualisation](docs/powerbi.png)

## Références de mise en œuvre

[Contrôles Canvas et vue code](https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/code-view) · [Connecteurs personnalisés](https://learn.microsoft.com/en-gb/connectors/custom-connectors/faq) · [Liste des environnements accessibles](https://learn.microsoft.com/en-us/rest/api/power-platform/environmentmanagement/environments/list-environments-for-user)

Le dépôt personnel est provisoire dans l’attente de l’invitation ERP-IGL5. Les sources ne contiennent ni compte réel de démonstration ni mot de passe.


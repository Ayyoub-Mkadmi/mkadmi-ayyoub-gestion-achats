# Dossier de recette de SmartProcure

## Vérifications obtenues le 17 décembre 2026

| Élément | Résultat observé | Limite |
|---|---|---|
| NAV, société principale | Page 50100, report 50100, brouillon et soumission vérifiés. DA000002 en attente pour 250. | Un compte existant. |
| Société SP QA | QA-REFUS rejetée. QA-ACHAT clôturée après deux réceptions standard. | Les profils sont simulés par le test dans une société isolée. |
| API privée | Neuf contrôles réussis en mode intégré sur SP QA. Conflit ETag refusé. | Identité Windows de la session pour le test. L’échange de mot de passe de la passerelle n’est pas testé. |
| Connecteur | Passerelle standard visible dans le tenant. API maker relue avec capacité gateway, authType Basic et URL http://localhost:5081/. | La disponibilité de la passerelle ne démontre pas encore un appel authentifié depuis Canvas. |
| Canvas | SmartProcureCanvas importée. Application trouvée dans le catalogue et dans Dataverse. Export .msapp identique octet par octet au paquet fourni. | La source de données effective doit être ajoutée dans Studio. Aucune exécution mobile revendiquée. |
| Automatisation | Trois flux importés. États Draft dans Dataverse et Stopped via le module maker. Les cinq références sont reconnues par PAC. | Aucun envoi, aucune approbation cloud vérifiée. Export du tenant bloqué sur la liaison du connecteur personnalisé. |
| Pilotage | 6 demandes, 480 engagés, 240 en attente, 1 retard et 25 % de refus. | Jeu CSV autonome, distinct du rapport NAV. |

## Séquence de reprise sur le poste

1. La passerelle standard est enregistrée sur le poste NAV. Vérifier que le service PBIEgwService est démarré et que le client affiche En ligne. Conserver la clé de récupération hors du projet.
2. Exécuter bridge/Start-Demo.ps1 si le service privé est arrêté. Il écoute uniquement sur 127.0.0.1:5081. Le premier démarrage associe l’employé Windows courant à sa demande NAV et utilise uniquement des adresses fictives. Conserver la configuration propre au poste dans .tools/actors.json. Un seul processus doit écouter sur ce port.
3. Utiliser la procédure de bridge/README.md pour créer la connexion individuelle dans l’environnement par défaut, sélectionner la passerelle du poste et tester Browse. Ne jamais exposer le service en HTTP hors du poste.
4. Dans Studio ajouter la source de données SmartProcure puis exécuter le vérificateur. Dans chaque flux corriger les références, le site SharePoint, la liste SPJournal et la boîte de test du support. Contrôler les destinataires avant activation. Les suffixes .invalid ne distribuent aucun message. Les droits techniques du tenant et les licences doivent être testés sur les comptes de laboratoire.
5. Vérifier un dossier refusé, une commande approuvée, une notification, une relance et une erreur contrôlée. Masquer toute identité dans les preuves. Enregistrer les exports après vérification et tourner la vidéo de démonstration avec le scénario de docs/guide.md.

## Commandes de contrôle

Avec Python, PyYAML et les dépendances de bridge/requirements.txt, lancer depuis la racine du dépôt.

```powershell
python -m unittest discover -s tests -p "*.py"
.\tests\NavSmoke.ps1
# Sur le poste de TP configuré avec SP QA et un profil employé
python tests/live_bridge.py
```

Le dernier test crée et supprime un brouillon fictif dans SP QA et consomme un numéro. Il utilise le client de test Flask en mémoire. Il ne modifie pas le mode d’authentification du processus local. Le scénario de réception est documenté dans [tests/README.md](../tests/README.md).

## Contrôle complémentaire du 17 décembre

Les quatre extensions ont été recompilées avec le compilateur AL 0.12.15355. Les lectures SOAP WSDL et OData ont réussi. La relecture OData de SP QA confirme QA-REFUS au statut Rejected sans commande et QA-ACHAT au statut Completed pour deux unités et un montant de 250 sur la commande 106024.

Le test Browse via la passerelle a renvoyé 401 au niveau de l’authentification NAV. Le [mode temporaire employé](../bridge/README.md) a ensuite permis une lecture locale de DA000002 avec contrôle du propriétaire. Le test depuis Power Apps reste à refaire avec cette connexion. Les 19 tests Python et les neuf contrôles de tests/live_bridge.py ont réussi localement.

Pour reconstruire le dossier après compilation sur une copie Git propre, exécuter `python package_submission.py ../SmartProcure.zip` avec un chemin de sortie libre. SHA256SUMS.txt contient les empreintes des fichiers livrés.

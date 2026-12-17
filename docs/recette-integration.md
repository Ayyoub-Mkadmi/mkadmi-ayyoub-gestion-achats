# Dossier de recette de SmartProcure

## Vérifications obtenues le 17 décembre 2026

| Élément | Résultat observé | Limite |
|---|---|---|
| NAV, société principale | Page 50100, report 50100, brouillon et soumission vérifiés. DA000002 en attente pour 250. | Un compte existant. |
| Société SP QA | QA-REFUS rejetée. QA-ACHAT clôturée après deux réceptions standard. | Les profils sont simulés par le test dans une société isolée. |
| API privée | Neuf contrôles réussis en mode intégré sur SP QA. Conflit ETag refusé. | Identité Windows de la session pour le test. L’échange de mot de passe de la passerelle n’est pas testé. |
| Connecteur | SmartProcure créé et retrouvé dans Dataverse. | Hôte de développement réservé. Passerelle et liaison HTTPS à configurer. |
| Canvas | SmartProcureCanvas importée. Application trouvée dans le catalogue et dans Dataverse. Export .msapp identique octet par octet au paquet fourni. | La source de données effective doit être ajoutée dans Studio. Aucune exécution mobile revendiquée. |
| Automatisation | Trois flux importés. États Draft dans Dataverse et Stopped via le module maker. Les cinq références sont reconnues par PAC. | Aucun envoi, aucune approbation cloud vérifiée. Export du tenant bloqué sur la liaison du connecteur personnalisé. |
| Pilotage | 6 demandes, 480 engagés, 240 en attente, 1 retard et 25 % de refus. | Jeu CSV autonome, distinct du rapport NAV. |

## Séquence de reprise sur le poste

1. Enregistrer la passerelle standard sur le poste NAV avec le compte de TP et conserver la clé de récupération hors du projet. Contrôler que son état est en ligne. Ne pas activer l’accès public aux ports de NAV.
2. Exécuter bridge/Start-Demo.ps1 si le service privé est arrêté. Il écoute uniquement sur 127.0.0.1:5081. Le premier démarrage associe l’employé Windows courant à sa demande NAV et utilise uniquement des adresses fictives. Conserver la configuration propre au poste dans .tools/actors.json. Un seul processus doit écouter sur ce port.
3. Mettre en place le point d’accès HTTPS privé décrit dans bridge/README.md. Dans le connecteur SmartProcure déjà créé, remplacer smartprocure.lab.invalid par le DNS interne, activer la passerelle locale et vérifier le mode Basic. Créer des connexions individuelles dans l’environnement par défaut. Contrôler Browse, le propriétaire, l’ETag et les droits de lecture avant toute opération d’écriture.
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

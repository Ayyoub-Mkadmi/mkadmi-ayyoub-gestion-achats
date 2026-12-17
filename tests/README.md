# Recette dans la société isolée SP QA

Le codeunit de test 50105 utilise la logique réellement installée de SP Rules et la comptabilisation standard Purch.-Post. Il ne doit être exécuté que sur une copie jetable du TP, avec un seul utilisateur NAV, son profil SP Actor existant et les deux profils fictifs. Les rôles manager et acheteur sont simulés temporairement dans SP QA. Les modifications du profil sont annulées ou rétablies avant chaque validation de transaction. Les factures restent hors périmètre.

Le test génère deux demandes déjà soumises par un propriétaire fictif. Il appelle directement les règles du codeunit pour la décision et la création de commande. Les vérifications OData du brouillon et de la soumission se déroulent séparément. Ce scénario ne vérifie pas les permissions entre identités distinctes, les notifications ou les flux cloud.

## Reproduction

Après l’installation décrite dans nav/README.md, exécuter depuis la racine avec le compilateur fourni sur le DVD NAV 2018. Les symboles incluent le paquet SmartProcure.app généré par Build.ps1.

```powershell
.\.tools\al\extension\bin\alc.exe /project:tests/nav /out:.tools/SPTests.app /packagecachepath:nav/al/.alpackages
# En administrateur, une seule fois sur une base neuve, sans société SP QA
.\tests\RunCycle.ps1 -CreateCopy -Install
# Contrôle ultérieur, sans créer de deuxième commande
.\tests\RunCycle.ps1
```

La société SP QA est déjà installée et testée sur le poste de développement. Une exécution après clôture sort sans refaire le cycle. Pour rejouer intégralement sur un autre poste, partir d’une base de laboratoire propre. Les numéros de pièces proviennent des séries standard.

## Observations du 17 décembre 2026

- QA-REFUS est passé à Rejected avec le motif « Budget atelier insuffisant ».
- QA-ACHAT a été approuvé puis transformé en commande 106024, ligne 10000, article 1000, deux unités à 125 HT.
- La réception 107037 a comptabilisé une unité. Le contrôle de clôture a renvoyé Receipt incomplete. Le codeunit 50106 isole cet échec attendu.
- La réception 107038 a soldé la quantité. Les deux lignes Posted Purchase Receipt Lines ont été vérifiées dans NAV. La quantité facturée reste nulle.
- La relecture OData a confirmé Completed et le numéro de commande. Aucun achat portant la référence QA-ACHAT dans la société d’origine.

![Deux lignes comptabilisées dans la société SP QA](../docs/reception.png)

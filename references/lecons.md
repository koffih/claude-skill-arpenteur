# Lecons deja payees

Ce qui a coute du temps, de l'argent ou une entorse a la regle lors de la premiere strategie ecrite par
cette methode (plateforme d'aide a domicile, treize chapitres en une nuit, decembre 2026). A relire au debut de chaque session.

## Serveurs en lecture seule

- **Requetes SQL par l'entree standard.** `ssh ALIAS 'docker exec -i <conteneur-db> psql -U postgres -d postgres -At' < requete.sql`.
  Deposer une requete par scp dans /tmp du serveur, meme supprimee aussitot, est deja une ecriture.
- **Depot appartenant a un autre compte.** `git log` refuse (« dubious ownership ») : utiliser
  `git -c safe.directory=<chemin> log`, sans toucher a la configuration de git.
- **Espacer les connexions SSH** et grouper les lectures : quatre ou cinq connexions par session suffisent.
- **Comptages agreges seulement.** Aucune donnee personnelle ne sort du serveur ; on compte, on ne liste pas.
- **Les fichiers SQLite ouverts « en lecture » creent des fichiers -shm et -wal** a cote de la base. Ouvrir avec
  `file:<chemin>?mode=ro&immutable=1` (URI) pour ne rien creer.

## Moissonneurs et dossiers locaux

- **Le business ne vit pas tout entier sur son serveur.** Les moissonneurs, pipelines et minuteries qui
  l'alimentent tournent souvent sur une autre machine (celle du proprietaire). L'inventaire lit aussi ces dossiers
  (parametre `--dossiers-locaux`), sinon la strategie propose de construire ce qui existe deja.
- **Une minuterie active n'est pas une source fraiche.** Noter pour chaque moissonneur la date de ses donnees
  d'entree (registres, fichiers telecharges) et pas seulement celle de son dernier passage : une chaine peut
  tourner toutes les heures sur des fichiers figes depuis des semaines.

## Recherches Perplexity

- **Une question longue et precise vaut mieux que trois courtes** : dire la date, les pays, les noms deja connus,
  ce qu'on veut distinguer, et demander des URL primaires. Environ 0,2 a 0,5 USD par appel.
- **En serie, jamais en parallele** : l'API rend 429. Le script tient un verrou et un plafond journalier.
- **Le delai du harnais est de 600 s** : une question trop vaste peut etre coupee et etre facturee quand meme.
  La reposer plus etroite.
- **La cle ne passe jamais en argument d'une commande** : elle serait visible dans la liste des processus. Le
  script la donne a curl par un descripteur de fichier. Ne pas lister les processus avec leurs arguments
  (`ps -o pid,etime,comm`, jamais `pgrep -af`).
- **Les fichiers bruts peuvent contenir des chaines qui ressemblent a des secrets** (jetons dans des URL de sites
  tiers) : `recherche/*/brut/` est ignore par git et le verificateur ne lit que .md et .json.

## GitHub

- **La recherche de GitHub exige tous les mots** : « unified inbox self-hosted » rend zero depot quand
  « unified inbox » en rend dix. Requetes de 1 a 3 mots, ou `topic:<sujet>`.
- **Les etoiles ne disent pas l'etat** : regarder la date du dernier commit et la licence avant de juger.

## Sources

- **Les sites publics africains et institutionnels refusent souvent les robots** (403) ou ne repondent pas
  depuis un serveur europeen : noter le code en fin de chapitre plutot que retirer la source.
- **Certaines pages officielles sont des applications JavaScript** sans texte lisible, ou des PDF images : le
  dire, et marquer la regle « a faire valider » au lieu de la deduire.
- **Les recherches inventent parfois des URL longues** qui rendent 404 : controler en HTTP avant de citer, et
  remplacer par la page d'accueil officielle de la source quand la page precise n'existe pas.

## Ecriture

- **Les chapitres de synthese debordent** (pilotage et feuille de route ont fait plus de 20 000 mots) : ils
  consolident tout ce qui precede. Le plancher est un minimum, la fourchette de 8 000 a 15 000 mots une cible ;
  un depassement se signale dans le journal.
- **Les renvois « section x.y » se perimment** quand on reordonne : les verifier avant le commit.
- **Les compteurs se contredisent d'un chapitre a l'autre** (nombre de chantiers, d'heures, de jours) : le
  chapitre suivant corrige et le dit, la synthese du livre accorde les chiffres.
- **Tirets interdits** : le tiret cadratin et le demi-cadratin arrivent par copie depuis les recherches. Les
  chercher dans tout ce qui est ecrit, pas seulement dans le chapitre.
- **Aucune preuve sociale inventee** : ni temoignage, ni chiffre d'utilisateurs, ni logo de partenaire qui
  n'existe pas. Les chiffres publics se calculent depuis la base.

## Session

- **Une etape par session**, terminee, commitee, journalisee. Le dossier de travail vit dans /tmp et se
  supprime en fin de session ; le noter dans le journal.
- **Le journal est la memoire** : la session suivante ne sait que ce qu'il dit. Y mettre les decisions qui
  attendent le gerant au fil de l'eau ; l'annexe du livre les rangera.

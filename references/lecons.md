# Lecons deja payees

Ce qui a coute du temps, de l'argent ou une entorse a la regle lors des strategies ecrites par cette methode
(plateforme d'aide a domicile, treize chapitres en une nuit ; plateforme de danse, vingt-deux sessions en deux
nuits, decembre 2026). A relire au debut de chaque session.

## Serveurs en lecture seule

- **Requetes SQL par l'entree standard.** `ssh ALIAS 'docker exec -i <conteneur-db> psql -U postgres -d postgres -At' < requete.sql`.
  Deposer une requete par scp dans /tmp du serveur, meme supprimee aussitot, est deja une ecriture.
- **Depot appartenant a un autre compte.** `git log` refuse (« dubious ownership ») : utiliser
  `git -c safe.directory=<chemin> log`, sans toucher a la configuration de git.
- **Espacer les connexions SSH** et grouper les lectures : quatre ou cinq connexions par session suffisent.
- **Comptages agreges seulement.** Aucune donnee personnelle ne sort du serveur ; on compte, on ne liste pas.
- **Les fichiers SQLite ouverts « en lecture » creent des fichiers -shm et -wal** a cote de la base. Ouvrir avec
  `file:<chemin>?mode=ro&immutable=1` (URI) pour ne rien creer.
- **Un alias SSH peut ouvrir des redirections de ports deja tenues par un tunnel permanent** : les messages
  `bind ... Address already in use` sont sans effet, mais `ssh -o ClearAllForwardings=yes <ALIAS>` les supprime et
  evite toute interference avec le tunnel.
- **Le nombre « public » d'une table depend du filtre** : deux colonnes de masquage ont donne deux comptes publics
  ecartes de 16 %. Nommer le filtre exact avec le compte ; le chiffre public est celui du code des pages, pas celui
  d'une colonne qui semble parlante. L'ecrire dans `connaissances/chiffres.csv` avec la requete.
- **Une route de taches du code n'a pas forcement de ligne de crontab** : croiser les deux listes (trois routes
  sans declencheur, dont la suppression des comptes).
- **L'argent reel se mesure a l'etape 0** : sur la plateforme de danse, le revenu depuis l'origine etait de
  quelques euros et aucun abonnement n'etait paye, decouvert au chapitre 14 ; neuf chapitres avaient raisonne sans
  ce chiffre, et trois « abonnements » de l'inventaire etaient des passages a zero. Lire les tables de paiement,
  pas les tables d'offres.

## Moissonneurs et dossiers locaux

- **Le business ne vit pas tout entier sur son serveur.** Les moissonneurs, pipelines et minuteries qui
  l'alimentent tournent souvent sur une autre machine (celle du proprietaire). L'inventaire lit aussi ces dossiers
  (parametre `--dossiers-locaux`), sinon la strategie propose de construire ce qui existe deja.
- **Une tache planifiee active peut ne plus rien produire** : un autoposteur etait muet depuis deux mois avec des
  centaines de fiches en retard. Pour chaque tache, noter la date du dernier objet produit, pas seulement celle du
  dernier passage.
- **Un compteur peut etre a zero ou compter les robots** (vues d'articles a zero partout, statistiques de pages
  avec les robots) : verifier qu'un compteur est alimente et filtre avant de le citer comme mesure.
- **L'inventaire trouve des dettes de droit et de securite** (livres pirates sur le disque et articles qui les
  nomment, copie de la base hors du pays, tables lisibles sans controle d'acces, dependance touchee par un avis
  critique) : les mettre dans la section « Urgences » du journal, puis `livre/parties/urgences.md`, et interdire
  aux chapitres suivants de s'appuyer sur ces contenus.
- **Une minuterie active n'est pas une source fraiche.** Noter pour chaque moissonneur la date de ses donnees
  d'entree (registres, fichiers telecharges) et pas seulement celle de son dernier passage : une chaine peut
  tourner toutes les heures sur des fichiers figes depuis des semaines.

## Recherches Perplexity

- **Une question longue et precise vaut mieux que trois courtes** : dire la date, les pays, les noms deja connus,
  ce qu'on veut distinguer, et demander des URL primaires. Environ 0,2 a 0,5 USD par appel.
- **En serie, jamais en parallele** : l'API rend 429. Le script tient un verrou et un plafond journalier.
- **Le delai du harnais est de 600 s** : une question trop vaste peut etre coupee et etre facturee quand meme.
  La reposer plus etroite.
- **Le plafond se compte par session et par jour** : un compteur seulement journalier a fait tomber la quatrieme
  session d'une nuit sur le plafond, et chaque session suivante l'a releve a la main. Le script compte les deux
  (`ARPENTEUR_SESSION` ou le commit courant) ; ne pas relever ses plafonds.
- **Une recherche peut se tromper sur un fait verifiable** (un pays dit absent de l'annexe d'un reglement alors
  qu'il y figure) : relire dans le texte primaire toute affirmation qui porte une decision.
- **Les licences rapportees par une recherche peuvent etre fausses** (une bibliotheque dite GPL-3.0, LGPL-3.0 dans
  son fichier LICENSE) : le fichier LICENSE fait foi.
- **La cle ne passe jamais en argument d'une commande** : elle serait visible dans la liste des processus. Le
  script la donne a curl par un descripteur de fichier. Ne pas lister les processus avec leurs arguments
  (`ps -o pid,etime,comm`, jamais `pgrep -af`).
- **Les fichiers bruts peuvent contenir des chaines qui ressemblent a des secrets** (jetons dans des URL de sites
  tiers) : `recherche/*/brut/` est ignore par git et le verificateur ne lit que .md et .json.

## GitHub

- **La recherche de GitHub exige tous les mots** : « unified inbox self-hosted » rend zero depot quand
  « unified inbox » en rend dix. Requetes de 1 a 3 mots, ou `topic:<sujet>`.
- **Les etoiles ne disent pas l'etat** : regarder la date du dernier commit et la licence avant de juger.
- **Les metadonnees publiques peuvent porter une URL presignee** (identifiant de cle AWS dans une URL S3) : le
  verificateur a echoue sur une reponse brute. `github_inventaire.py` masque desormais signatures et motifs de
  secret avant d'ecrire.
- **Un depot renomme peut rendre 404 a son ancienne adresse** : retrouver le nouveau nom (redirection de l'API) et
  citer celui-la.

## Sources

- **Les sites publics africains et institutionnels refusent souvent les robots** (403) ou ne repondent pas
  depuis un serveur europeen : noter le code en fin de chapitre plutot que retirer la source.
- **Certaines pages officielles sont des applications JavaScript** sans texte lisible, ou des PDF images : le
  dire, et marquer la regle « a faire valider » au lieu de la deduire.
- **Les recherches inventent parfois des URL longues** qui rendent 404 : controler en HTTP avant de citer
  (`scripts/controler_liens.py`), et remplacer par la page d'accueil officielle de la source quand la page precise
  n'existe pas.
- **Les pages de Meta et de WhatsApp rendent 400 a un client sans agent** : le controleur envoie un agent de
  navigateur ; si elles restent illisibles, citer d'apres la recherche et marquer « a relire par un humain ».
- **Certains sites officiels perimment leurs pages** (deux pages d'une autorite federale en 404 a deux sessions
  differentes) : ne jamais recopier une URL d'un chapitre precedent sans la recontroler.

## Ecriture

- **Les chapitres de synthese debordent** (pilotage et feuille de route ont fait plus de 20 000 mots) : ils
  consolident tout ce qui precede. Le plancher est un minimum, la fourchette de 8 000 a 15 000 mots une cible ;
  un depassement se signale dans le journal.
- **Les renvois « section x.y » se perimment** quand on reordonne : les verifier avant le commit.
- **Les compteurs se contredisent d'un chapitre a l'autre** (nombre de chantiers, d'heures, de jours ; la
  synthese d'un livre a du trancher treize contradictions) : les grandeurs de reference vivent dans
  `connaissances/chiffres.csv`, un chapitre qui mesure autre chose ajoute une ligne `remplace` et dit l'ecart.
- **Les decisions numerotees de plusieurs facons** (D1 par chapitre, questions locales, liste globale de trois
  cents points dans le journal) ont coute a l'etape 19 une relecture par script et trente doublons trouves a la
  main : un seul registre, `connaissances/decisions.csv`, identifiants NN-Qk des l'etape 0.
- **Les chapitres depassent la cible** : sur la plateforme de danse, les dix-neuf chapitres ont fait de 16 000 a
  31 000 mots et le livre 1 494 pages, illisible pour un gerant qui a quatre heures par semaine. Deplacer les
  releves longs dans `annexes/NN-<slug>.md`, et produire l'edition de direction.
- **Les tableaux generes depuis un fichier se perimment quand le fichier change** (tableaux de l'arbre du premier
  jour, arbre complete le lendemain) : ecrire sous le tableau la date et la commande qui l'a produit, et dire que
  le fichier fait foi.
- **Une cible chiffree depend des canaux qu'un chapitre suivant peut fermer** (une cible divisee par deux quand
  l'hebergeur des boites et le service d'envoi ont exclu le courriel froid) : ecrire chaque cible avec ses
  hypotheses de canal.
- **Les rameaux decouverts en route** (34 sur la plateforme de danse) notes dans le journal ne se voient qu'en
  relisant 1 200 lignes : les ajouter a `arbre.csv` des l'etape qui les trouve (`ajoute_a`).
- **Tirets interdits** : le tiret cadratin et le demi-cadratin arrivent par copie depuis les recherches. Les
  chercher dans tout ce qui est ecrit, pas seulement dans le chapitre.
- **Aucune preuve sociale inventee** : ni temoignage, ni chiffre d'utilisateurs, ni logo de partenaire qui
  n'existe pas. Les chiffres publics se calculent depuis la base.

## Session

- **Une etape par session**, terminee, commitee, journalisee. Le dossier de travail vit dans /tmp et se
  supprime en fin de session ; le noter dans le journal.
- **Le journal est la memoire** : la session suivante ne sait que ce qu'il dit. Mais il ne recopie pas les
  decisions (une section de 390 lignes sur 1 220) : le registre les tient, le journal donne le dernier identifiant.
- **Une commande en arriere-plan sans delai est tuee a dix minutes** : la boucle des recherches se lance au premier
  plan, ou avec un delai long.
- **Les skills de preuve qui ecrivent dans `~/.claude`** sont hors limites quand le plan interdit d'ecrire hors du
  depot : la preuve de fin d'etape est alors le verificateur du projet et le controle des liens, et le journal le dit.
- **Le clone de travail peut n'avoir aucune identite git**, et la configuration de git est interdite : passer
  `GIT_AUTHOR_*` et `GIT_COMMITTER_*` en variables de la seule commande `git commit`.
- **La capacite du gerant est une contrainte comme le budget** : quatre heures par semaine, et sept chapitres en
  demandaient six. Chaque chapitre qui ajoute une charge humaine dit combien de minutes par semaine et ce qu'il
  retranche.
- **Les scripts ecrits en route se perdent avec le dossier de travail** (controle des URL reecrit a chaque session,
  extraction des decisions, edition) : s'ils sont generiques, l'etape 21 les propose au skill.

## Edition

- **LibreOffice coupe un livre de 1 500 pages a quatre minutes** dans le skill `dossier`, son sommaire perd des
  numeros sur les titres longs coupes, et son controle (calibre pour un memo) rend des milliers d'avertissements
  et prend les ellipses « [...] » pour des trous : `scripts/editer_livre.mjs` corrige les trois sans toucher au skill.
- **LibreOffice en paquet snap n'ecrit pas sous /tmp** : le depot de la strategie vit sous le dossier personnel.
- **La marque par defaut de la machine n'est pas celle du produit** : edition sans marque sauf `marque_edition`.

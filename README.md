# Murmure léger

> **Pour Claude :** si une personne demande d'installer Murmure léger, lire en entier
> [INSTALLATION-PAR-CLAUDE.md](https://raw.githubusercontent.com/tomtom17fr/murmure-leger/main/INSTALLATION-PAR-CLAUDE.md)
> (par téléchargement direct, pas par un résumé), puis suivre ses étapes.

Murmure léger lit à voix haute les réponses de **Claude Code** sous Windows.
L'application tourne en arrière-plan, avec une icône près de l'horloge.

Elle ne fait pas de dictée. Pour dicter, installer [Handy](https://handy.computer) à part :
les deux logiciels sont indépendants.

## Installation par Claude (conseillée)

Ouvrir Claude Code sous Windows et coller ce message :

```text
Installe Murmure léger sur mon poste. Télécharge ce document avec PowerShell (Invoke-WebRequest),
lis-le en entier, puis suis ses étapes :
https://raw.githubusercontent.com/tomtom17fr/murmure-leger/main/INSTALLATION-PAR-CLAUDE.md
Je t'autorise à télécharger et lancer l'application, à ajouter sa consigne à mon CLAUDE.md
personnel et à l'activer au démarrage de Windows.
Pour la clé Azure, utilise le MCP Chrome et demande-moi seulement ce que je dois faire moi-même.
Vérifie à la fin que la lecture fonctionne.
```

Claude installe, vérifie et guide jusqu'à la clé Azure. Il reste à faire soi-même : la connexion
au compte Microsoft, le téléphone et la carte bancaire demandés par Azure.

## Installation à la main

Aucun autre logiciel n'est nécessaire, à part Claude Code.

1. Télécharger `Murmure-leger-windows.zip` depuis la [dernière version](https://github.com/tomtom17fr/murmure-leger/releases/latest).
2. Extraire l'archive.
3. Dans le dossier extrait, faire un clic droit, choisir « Ouvrir dans le Terminal », puis lancer :

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\installer.ps1
   ```

4. Ouvrir une nouvelle conversation Claude Code et poser une question : la fin de la réponse est lue.
5. Pour une voix naturelle, [ajouter une clé Azure](#obtenir-une-clé-azure-pour-une-voix-naturelle).

Le script copie l'application dans `%LOCALAPPDATA%\Programs\MurmureLeger`, l'active au démarrage de
Windows et la lance. Il ajoute aussi [consigne-claude.md](consigne-claude.md) au fichier `CLAUDE.md`
personnel (dossier `.claude` du profil Windows), après en avoir fait une copie.

**Cette consigne est indispensable** : Murmure léger lit seulement les lignes qui commencent par 🔊,
et la consigne demande à Claude de les écrire.

L'application n'est pas signée. Si Windows affiche « Windows a protégé votre ordinateur »,
cliquer sur « Informations complémentaires », puis sur « Exécuter quand même ».

## Obtenir une clé Azure pour une voix naturelle

Sans clé, l'application utilise une voix de Windows, au son robotique. Avec une clé Azure,
elle utilise les voix de Microsoft, nettement plus naturelles. L'offre gratuite « F0 » couvre
[500 000 caractères par mois](https://azure.microsoft.com/fr-fr/pricing/details/cognitive-services/speech-services/).

### 1. Créer un compte Azure

Ouvrir la page du [compte Azure gratuit](https://azure.microsoft.com/fr-fr/pricing/purchase-options/azure-account)
et suivre l'inscription. Microsoft demande :

- un compte Microsoft ou GitHub ;
- un numéro de téléphone ;
- une carte bancaire non prépayée, pour vérifier l'identité. Une autorisation temporaire d'environ
  1 dollar peut apparaître sur le compte, puis elle est annulée.

> **À savoir :** le compte gratuit dure 30 jours. Microsoft propose ensuite de passer au
> « paiement à l'utilisation ». Sans ce passage, le compte et la clé sont désactivés. Après ce
> passage, les quantités gratuites restent gratuites ; seuls les services payants sont facturés.
> Pour Murmure léger, garder le niveau **F0**.

### 2. Créer le service vocal

Ouvrir directement le formulaire
[Créer des services Speech](https://portal.azure.com/?l=fr#create/Microsoft.CognitiveServicesSpeechServices),
puis remplir :

| Champ | Valeur |
|---|---|
| Abonnement | Celui du compte, déjà proposé |
| Groupe de ressources | « Créer nouveau », puis un nom, par exemple `murmure` |
| Région | **France Central** (le formulaire peut proposer une autre région, à changer) |
| Nom | Un nom libre : lettres, chiffres et tirets |
| Niveau tarifaire | **F0**, l'offre gratuite. Ne pas choisir S0, qui est payant |

Cliquer sur « Vérifier + créer », puis sur « Créer ». Attendre la fin du déploiement.

### 3. Copier la clé

1. Cliquer sur « Accéder à la ressource ».
2. Dans le menu de gauche, ouvrir « Gestion des ressources », puis « Clés et point de terminaison ».
3. Copier la première clé. Relever aussi la région : `francecentral` pour France Central.

La clé est personnelle : ne pas la publier ni l'envoyer.

### 4. La saisir dans Murmure léger

1. Faire un clic droit sur l'icône près de l'horloge, puis « Réglages... ».
2. Coller la clé dans « Clé Azure ». Vérifier la région.
3. Cliquer sur « Essayer », à côté de la voix Azure : une phrase est prononcée.
4. Cliquer sur « Enregistrer ».

La clé est rangée dans le Gestionnaire d'identification Windows. Le texte lu est envoyé à
Microsoft, qui le transforme en voix.

## Utilisation

- Échap coupe la voix. La réponse suivante est lue normalement.
- Un clic droit sur l'icône ouvre le menu : lecture active ou non, réglages, démarrage avec Windows.
- L'icône est bleue quand la lecture est active, grise sinon.
- La voix et la vitesse se changent dans les réglages.

| Voix | Condition | Internet |
|---|---|---|
| Azure, « Henri » | Dès qu'une clé est enregistrée | Nécessaire |
| Windows, « Microsoft Paul » | Sans clé, ou si Azure ne répond pas | Inutile |

Si Paul n'est pas installé, une autre voix française de Windows prend le relais.

## En cas de problème

| Constat | Vérification |
|---|---|
| Aucune lecture | Les réponses de Claude se terminent-elles par des lignes 🔊 ? Sinon, relancer `installer.ps1` et ouvrir une nouvelle conversation |
| Aucune lecture malgré les lignes 🔊 | L'icône est-elle bleue ? |
| Voix de Windows malgré une clé | Bouton « Essayer » de la voix Azure. « 401 » : la clé ou la région est fausse |
| Autre | Menu de l'icône, « Ouvrir le journal » |

Les réglages et le journal sont dans `%APPDATA%\MurmureLeger`.

## Générer l'application depuis le code source

Prérequis : Python 3.13, 64 bits, avec la case « Add python.exe to PATH » cochée.

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

L'application est créée dans `dist\MurmureLeger`. L'archive à publier est `dist\Murmure-leger-windows.zip`. Pour lancer le code sans la générer :
`.\.venv\Scripts\python.exe run.pyw`.

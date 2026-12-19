# Installation de Murmure léger par Claude Code

Ce document s'adresse à Claude Code, quand une personne lui demande d'installer Murmure léger.
But : à la fin, chaque réponse de Claude Code est lue à voix haute, sans autre action.

## Ce que l'installation change sur le poste

| N° | Élément | Emplacement |
|---|---|---|
| 1 | Application | `%LOCALAPPDATA%\Programs\MurmureLeger` |
| 2 | Consigne de lecture, ajoutée à la fin du fichier (copie de sauvegarde faite avant) | `%USERPROFILE%\.claude\CLAUDE.md` |
| 3 | Lancement avec Windows | `MurmureLeger.vbs` dans le dossier Démarrage |
| 4 | Réglages et journal | `%APPDATA%\MurmureLeger` |
| 5 | Clé Azure, facultative | Gestionnaire d'identification Windows |

Aucun droit d'administrateur n'est nécessaire. Python n'est pas nécessaire.

Si la personne n'a pas déjà donné son accord pour ces changements, lui montrer ce tableau et
demander une seule confirmation avant l'étape 1.

Lancer toutes les commandes de ce document dans PowerShell, pas dans Bash.

## Répartition des rôles

Claude fait tout, sauf ces actions réservées à la personne :

- se connecter à son compte Microsoft et valider les codes reçus ;
- saisir son téléphone et sa carte bancaire pendant l'inscription Azure ;
- accepter les conditions d'utilisation et tout passage à une offre payante.

Pour chacune, ouvrir la bonne page, dire quoi faire, puis attendre la confirmation.

## Étape 1 - Installer l'application

Claude Code doit tourner sous Windows. Une session lancée dans WSL n'est pas lue.

Télécharger et extraire (24 Mo ; prévoir un délai de 10 minutes pour la commande) :

```powershell
$ProgressPreference = "SilentlyContinue"
$d = Join-Path $env:TEMP "murmure-leger-installation"
New-Item -ItemType Directory -Force $d | Out-Null
Invoke-WebRequest -UseBasicParsing "https://github.com/tomtom17fr/murmure-leger/releases/latest/download/Murmure-leger-windows.zip" -OutFile "$d\m.zip"
Expand-Archive "$d\m.zip" $d -Force
```

Lire `installer.ps1`, `ajouter-consigne.ps1` et `consigne-claude.md` dans le dossier extrait, vérifier
qu'ils font seulement les changements du tableau, puis installer :

```powershell
$d = Join-Path $env:TEMP "murmure-leger-installation"
powershell -NoProfile -ExecutionPolicy Bypass -File "$d\Murmure-leger\installer.ps1"
```

Résultat attendu : `INSTALLATION REUSSIE`. Sinon, lire l'erreur et le journal.

## Étape 2 - Vérifier la lecture

Lancer une nouvelle session courte : elle charge la consigne ajoutée à l'étape 1.

```powershell
$log = "$env:APPDATA\MurmureLeger\murmure-leger.log"
$avant = @(Select-String $log -Pattern "son en cours").Count
claude -p "Réponds en une phrase : la lecture vocale fonctionne."
foreach ($i in 1..60) { if (@(Select-String $log -Pattern "son en cours").Count -gt $avant) { break }; Start-Sleep -Milliseconds 500 }
Get-Content $log -Encoding utf8 -Tail 8
```

Si la commande `claude` est introuvable ou refusée, demander à la personne d'ouvrir une nouvelle
session Claude Code et d'y écrire « Bonjour », puis lire le journal.

| N° | Contrôle | Attendu |
|---|---|---|
| 1 | Réponse affichée | Elle se termine par au moins une ligne 🔊 |
| 2 | Journal | `[lecture] réponse lue`, puis `[audio] son en cours` |
| 3 | Personne | Elle confirme avoir entendu la voix |

À ce stade, la voix est celle de Windows, au son robotique.

## Étape 3 - Obtenir la clé Azure, pour une voix naturelle

Demander à la personne si elle veut cette étape. L'annoncer clairement : Microsoft demande une carte
bancaire, et le compte gratuit dure 30 jours. Il faut ensuite accepter le « paiement à l'utilisation »
pour garder la clé ; l'offre F0 reste gratuite jusqu'à 500 000 caractères par mois.

Il faut un MCP qui pilote Chrome. S'il est absent et que Node.js est installé :

```powershell
claude mcp add --scope user chrome-devtools '--' cmd /c npx -y chrome-devtools-mcp@latest
```

Le MCP est disponible après la réouverture de Claude Code. Avant la fermeture, donner à la personne
cette phrase à coller dans la nouvelle session :

```text
Reprends l'installation de Murmure léger à l'étape 3 de ce document, à télécharger et lire en entier :
https://raw.githubusercontent.com/tomtom17fr/murmure-leger/main/INSTALLATION-PAR-CLAUDE.md
```

Sans MCP, guider la personne avec la partie Azure de <https://github.com/tomtom17fr/murmure-leger#readme>.

1. Ouvrir <https://portal.azure.com>. La personne se connecte, ou crée son compte sur
   <https://azure.microsoft.com/fr-fr/pricing/purchase-options/azure-account>.
   Utiliser son compte personnel, pas celui de son entreprise.
2. Ouvrir <https://portal.azure.com/?l=fr#create/Microsoft.CognitiveServicesSpeechServices>.
   Le chargement peut dépasser une minute ; en cas d'erreur, ouvrir de nouveau l'adresse.
3. Remplir « Créer des services Speech » :

   | Champ | Valeur |
   |---|---|
   | Abonnement | Celui de la personne |
   | Groupe de ressources | « Créer nouveau » : `murmure` |
   | Région | `France Central` (une autre région peut être proposée au départ) |
   | Nom | `murmure-` suivi de quelques chiffres |
   | Niveau tarifaire | **F0**, gratuit. Ne pas prendre S0, payant |

   Si F0 n'est pas proposé, chercher une ressource Speech F0 déjà présente dans le compte et
   utiliser sa clé et sa région. Sinon, s'arrêter et prévenir la personne.

4. Cliquer sur « Vérifier + créer ». Relire le niveau F0 avec la personne ; elle clique sur « Créer ».
5. Après le déploiement : « Accéder à la ressource », « Gestion des ressources »,
   « Clés et point de terminaison ».
6. Sur cette page, ne faire ni capture ni lecture du contenu : la clé ne doit pas entrer dans la
   conversation. La personne clique sur le bouton de copie de la clé 1, donne la région affichée,
   puis le confirme.
7. Enregistrer la clé, avec la région en minuscules et sans espace (`francecentral` pour France Central) :

   ```powershell
   $p = Start-Process "$env:LOCALAPPDATA\Programs\MurmureLeger\MurmureLeger.exe" -ArgumentList "--cle-azure","francecentral" -Wait -PassThru
   $p.ExitCode
   ```

| Code | Sens |
|---|---|
| 0 | Clé essayée, acceptée et enregistrée ; presse-papiers vidé |
| 1 | Erreur inattendue : lire le journal |
| 2 | Le presse-papiers ne contient pas une clé : refaire la copie |
| 3 | Azure refuse : clé ou région fausse. Une clé toute neuve peut demander quelques minutes |

L'application prend la clé en compte sans redémarrage. Le journal affiche `voix Azure`.

Si l'historique du presse-papiers est actif (touches Windows + V), la personne y supprime la clé.

## Étape 4 - Contrôle final

1. Refaire l'étape 2. Le journal affiche `son en cours (24000 Hz)` avec Azure, `16000 Hz` avec Windows.
2. Vérifier que `MurmureLeger.vbs` existe dans le dossier Démarrage :
   `Test-Path "$([Environment]::GetFolderPath('Startup'))\MurmureLeger.vbs"`.
3. Dire à la personne :
   - les sessions Claude Code déjà ouvertes sont à rouvrir pour charger la consigne ;
   - Échap coupe la voix ;
   - l'icône près de l'horloge donne accès aux réglages.

## Dépannage

| Constat | Cause probable | Action |
|---|---|---|
| Pas de ligne 🔊 dans les réponses | Consigne non chargée | Vérifier `CLAUDE.md`, rouvrir la session |
| Lignes 🔊 présentes, pas de « réponse lue » | Application arrêtée ou lecture inactive | Lancer `Start-Process "$env:LOCALAPPDATA\Programs\MurmureLeger\MurmureLeger.exe"`, puis demander si l'icône est bleue |
| « réponse lue », pas de son | Sortie audio | Lire les lignes `[audio]` et `[synthèse]` ; vérifier le volume |
| `[azure] échec` | Clé, région ou réseau | Refaire l'étape 3.7 ; la voix de Windows prend le relais |

## Désinstallation

1. Effacer la clé : réglages, bouton « Effacer », puis « Enregistrer ».
2. Quitter l'application par son icône.
3. Supprimer les éléments 1, 3 et 4 du premier tableau.
4. Retirer la partie « Lecture vocale (Murmure léger) » de `CLAUDE.md`.

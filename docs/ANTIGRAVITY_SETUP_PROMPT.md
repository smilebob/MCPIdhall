# One-Prompt Setup for Google Antigravity (Remote or Local MCP + Skill)

> 🇬🇧 **English** below | 🇫🇷 [**Version française**](#version-française--installation-en-1-prompt-pour-antigravity-distant-ou-local)

Copy-paste the single prompt below into **Google Antigravity** (works on **Linux, macOS, and Windows**).
Antigravity will ask you whether you want to connect to a **remote team MCP server** (`streamable-http`) or **install the MCP server locally** on your machine (`stdio`), then configure everything automatically without overwriting your existing setup.

For privacy, **you do not need to paste your IDhall JWT token in the prompt**: leave `<YOUR_IDHALL_JWT_TOKEN>` untouched and Antigravity will finish the entire setup and show you the exact local file and line where to paste your token.

---

## English Prompt

````markdown
Automatically configure the **IDhall** MCP server and install the official **idhall** skill in my Antigravity environment, adapting automatically to my operating system (Linux, macOS, or Windows) without overwriting any existing configuration.

Optional parameters:
- IDhall JWT token (optional — recommended to leave as placeholder for privacy): `<YOUR_IDHALL_JWT_TOKEN>`

*(Do NOT ask me to paste my JWT token into the chat if it is omitted or left as a placeholder.)*

Steps to perform:

0. **Choose the deployment mode**
   - Ask me first which mode I want to configure:
     1. **Remote MCP server (`streamable-http`)** — connect to an existing shared HTTPS (or local LAN HTTP) MCP server (if I choose this mode, also ask me for the remote server URL).
     2. **Local MCP server (`stdio`)** — install `MCPIdhall` directly on my machine using `git` + `uv`.

1. **Locate Antigravity configuration (non-destructive)**
   - Detect my OS and locate my active `mcp_config.json` file in my user profile (`.gemini/config/mcp_config.json` inside `$HOME` on Linux/macOS or `%USERPROFILE%` on Windows; create directories/file if needed).
   - Detect whether a real JWT token was provided above or if it is empty / still `<YOUR_IDHALL_JWT_TOKEN>`. Never print or log a real JWT token in plain text in your response, commands, or logs.
   - Preserve all other entries already present in `mcpServers` and update only `mcpServers.idhall`.

2. **Execute the chosen branch**

   - **Branch A — Remote MCP server (`streamable-http`)**
     1. Ensure the remote server URL ends with `/mcp` (append `/mcp` if missing).
     2. Write into `mcpServers.idhall`:
        ```json
        "idhall": {
          "url": "<REMOTE_MCP_SERVER_URL_WITH_MCP>",
          "headers": {
            "Authorization": "Bearer <TOKEN_OR_PLACEHOLDER>"
          }
        }
        ```
        *(Use `<YOUR_IDHALL_JWT_TOKEN>` as placeholder if no real token was provided.)*
     3. Download the complete `skills/idhall/` folder (`SKILL.md` and the full `references/` subfolder) from the `main` branch of `https://github.com/smilebob/MCPIdhall` (using any tool available on my OS: `git`, `curl`, `Invoke-WebRequest`, or Python), copy it to `.gemini/config/skills/idhall/` inside my home directory, and clean up any temporary directory.
     4. Verify reachability by calling `/health` on the same origin as the configured URL (expect HTTP 200).

   - **Branch B — Local MCP server (`stdio`)**
     1. Check that `git` and `uv` are installed. If `uv` is missing, install it automatically using the official installer for my OS (`curl -LsSf https://astral.sh/uv/install.sh | sh` on Linux/macOS or `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` on Windows).
     2. Choose the standard local install directory for my OS:
        - Linux / macOS: `$HOME/.local/share/MCPIdhall`
        - Windows: `%LOCALAPPDATA%\MCPIdhall`
     3. Clone `https://github.com/smilebob/MCPIdhall.git` into that directory (or run `git pull --ff-only` if it already exists), then run `uv sync` inside it.
     4. Copy `skills/idhall/` from the local clone into `.gemini/config/skills/idhall/` inside my home directory.
     5. Write into `mcpServers.idhall` (using the resolved absolute path of the install directory):
        ```json
        "idhall": {
          "command": "uv",
          "args": ["--directory", "<ABSOLUTE_INSTALL_DIR>", "run", "mcp-idhall"],
          "env": {
            "IDHALL_API_TOKEN": "<TOKEN_OR_PLACEHOLDER>"
          }
        }
        ```
        *(Use `<YOUR_IDHALL_JWT_TOKEN>` as placeholder if no real token was provided.)*
     6. Verify the local environment with `uv --directory "<ABSOLUTE_INSTALL_DIR>" run python -c "import mcp_idhall"`.

3. **Verify skill files & guide final token setup**
   - Confirm that `SKILL.md` and all `references/` files (`api_cheatsheet.md`, `workflows.md`, `idhall_concepts.md`, `templates_and_errors.md`) exist in my global skills directory.
   - **If no real JWT token was provided in this prompt**, end with clear step-by-step instructions explaining:
     1. Where to generate a personal JWT token in IDhall (**My Account → Login & Security → REST API authentication tokens**).
     2. The exact local file path of my `mcp_config.json` to open in an editor.
     3. Which exact line to update:
        - Remote mode: replace `<YOUR_IDHALL_JWT_TOKEN>` in `"Authorization": "Bearer <YOUR_IDHALL_JWT_TOKEN>"`.
        - Local mode: replace `<YOUR_IDHALL_JWT_TOKEN>` in `"IDHALL_API_TOKEN": "<YOUR_IDHALL_JWT_TOKEN>"`.
   - Finally, tell me to reload MCP servers (or restart Antigravity) and offer to run `idhall_whoami` to confirm my IDhall account is properly recognized.
````

---

## Version française — Installation en 1 prompt pour Antigravity (Distant ou Local)

Copiez-collez l'unique prompt ci-dessous dans **Google Antigravity** (compatible **Linux, macOS et Windows**).
Antigravity vous demandera au démarrage si vous souhaitez vous connecter à un **serveur MCP distant** (`streamable-http`) ou **installer le serveur MCP localement** sur votre poste (`stdio`), puis configurera le tout automatiquement sans rien écraser.

Par mesure de confidentialité, **vous n'êtes pas obligé de coller votre jeton JWT IDhall dans le prompt** : laissez `<MON_JETON_JWT_IDHALL>` tel quel, Antigravity terminera toute l'installation et vous indiquera à la fin le fichier exact et la ligne où coller votre jeton localement.

````markdown
Configure automatiquement le serveur MCP **IDhall** ainsi que la skill officielle **idhall** dans mon environnement Antigravity, en t'adaptant automatiquement à mon système d'exploitation (Linux, macOS ou Windows) et sans rien écraser de ma configuration existante.

Paramètre optionnel :
- Jeton JWT IDhall (optionnel — recommandé de laisser le placeholder pour confidentialité) : `<MON_JETON_JWT_IDHALL>`

*(NE ME DEMANDE PAS de coller mon jeton JWT dans le chat s'il est absent ou laissé en placeholder.)*

Étapes à exécuter :

0. **Choix du mode d'installation**
   - Demande-moi d'abord quel mode je souhaite configurer :
     1. **Serveur MCP distant (`streamable-http`)** — connexion à un serveur MCP partagé en HTTPS ou en HTTP sur réseau local (si je choisis ce mode, demande-moi également l'URL du serveur MCP distant).
     2. **Serveur MCP local (`stdio`)** — installation de `MCPIdhall` directement sur mon poste avec `git` + `uv`.

1. **Repérer la configuration Antigravity (sans rien écraser)**
   - Détecte mon OS et repère mon fichier `mcp_config.json` actif dans mon profil utilisateur (`.gemini/config/mcp_config.json` dans `$HOME` sous Linux/macOS ou `%USERPROFILE%` sous Windows ; crée les dossiers/fichier si nécessaire).
   - Détecte si un vrai jeton JWT a été collé ci-dessus ou s'il est vide / resté à `<MON_JETON_JWT_IDHALL>`. Ne réaffiche jamais un vrai jeton JWT en clair dans ta réponse, tes commandes ni tes logs.
   - Préserve tous les autres serveurs déjà présents dans `mcpServers` et ne modifie que `mcpServers.idhall`.

2. **Exécuter la branche choisie**

   - **Branche A — Serveur MCP distant (`streamable-http`)**
     1. Vérifie que l'URL du serveur MCP distant se termine bien par `/mcp` (ajoute `/mcp` à la fin si absent).
     2. Renseigne dans `mcpServers.idhall` :
        ```json
        "idhall": {
          "url": "<URL_SERVEUR_MCP_DISTANT_AVEC_MCP>",
          "headers": {
            "Authorization": "Bearer <JETON_OU_PLACEHOLDER>"
          }
        }
        ```
        *(Conserve `<MON_JETON_JWT_IDHALL>` comme placeholder si aucun vrai jeton n'a été fourni.)*
     3. Télécharge le dossier `skills/idhall/` complet (`SKILL.md` et tout le sous-dossier `references/`) depuis la branche `main` de `https://github.com/smilebob/MCPIdhall` (via un outil disponible sur mon OS : `git`, `curl`, `Invoke-WebRequest` ou Python), copie-le dans `.gemini/config/skills/idhall/` dans mon dossier personnel, puis supprime tout répertoire temporaire utilisé.
     4. Vérifie l'accessibilité du serveur en appelant `/health` sur la même origine que l'URL configurée (code HTTP 200 attendu).

   - **Branche B — Serveur MCP local (`stdio`)**
     1. Vérifie que `git` et `uv` sont installés. Si `uv` est absent, installe-le automatiquement avec l'installeur officiel adapté à mon OS (`curl -LsSf https://astral.sh/uv/install.sh | sh` sous Linux/macOS ou `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` sous Windows).
     2. Utilise le dossier d'installation standard selon mon OS :
        - Linux / macOS : `$HOME/.local/share/MCPIdhall`
        - Windows : `%LOCALAPPDATA%\MCPIdhall`
     3. Clone `https://github.com/smilebob/MCPIdhall.git` dans ce dossier (ou exécute `git pull --ff-only` s'il existe déjà), puis lance `uv sync` à l'intérieur.
     4. Copie `skills/idhall/` depuis le clone local vers `.gemini/config/skills/idhall/` dans mon dossier personnel.
     5. Renseigne dans `mcpServers.idhall` (avec le chemin absolu résolu du dossier d'installation) :
        ```json
        "idhall": {
          "command": "uv",
          "args": ["--directory", "<CHEMIN_ABSOLU_INSTALLATION>", "run", "mcp-idhall"],
          "env": {
            "IDHALL_API_TOKEN": "<JETON_OU_PLACEHOLDER>"
          }
        }
        ```
        *(Conserve `<MON_JETON_JWT_IDHALL>` comme placeholder si aucun vrai jeton n'a été fourni.)*
     6. Vérifie l'environnement local avec `uv --directory "<CHEMIN_ABSOLU_INSTALLATION>" run python -c "import mcp_idhall"`.

3. **Vérifier la skill et guider la saisie locale du jeton si absent**
   - Vérifie que `SKILL.md` et tous les fichiers de `references/` (`api_cheatsheet.md`, `workflows.md`, `idhall_concepts.md`, `templates_and_errors.md`) sont bien présents dans mon dossier global de skills.
   - **Si aucun vrai jeton JWT n'a été fourni dans ce prompt**, termine par des instructions claires expliquant :
     1. Où générer son jeton JWT personnel dans IDhall (**Mon compte → Connexion et sécurité → Jetons d'authentification pour l'API REST**).
     2. Le chemin exact du fichier `mcp_config.json` local à ouvrir dans un éditeur.
     3. Quelle ligne exacte modifier avant d'enregistrer :
        - En mode distant : remplacer `<MON_JETON_JWT_IDHALL>` dans `"Authorization": "Bearer <MON_JETON_JWT_IDHALL>"`.
        - En mode local : remplacer `<MON_JETON_JWT_IDHALL>` dans `"IDHALL_API_TOKEN": "<MON_JETON_JWT_IDHALL>"`.
   - Enfin, indique-moi de recharger les serveurs MCP (ou redémarrer Antigravity) puis propose-moi de lancer un test `idhall_whoami` pour confirmer que mon compte IDhall est bien reconnu.
````

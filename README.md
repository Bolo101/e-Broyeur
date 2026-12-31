# e-Broyeur : effacement sécurisé et formatage de disques 💽

<div style="display: flex; align-items: center;">
  <img src="./img/background" alt="Logo" width="120" style="margin-right: 20px;">
  <p>
    <b>e-Broyeur</b> est un outil permettant d’effacer de manière sécurisée les données des supports de stockage, tout en offrant la possibilité de formater avec le système de fichiers de votre choix (EXT4, NTFS ou VFAT). Il prend en charge l’effacement parallèle de plusieurs disques avec un nombre configurable de passes d’écrasement pour une sanitisation approfondie des données.
  </p>
</div>

> ⚠️ **Les données effacées sont définitivement perdues.** Vérifiez deux fois les disques sélectionnés.

## Principe de fonctionnement

Supprimer un fichier ou formater rapidement un disque laisse les données récupérables. e-Broyeur **réécrit** le disque, puis le prépare à resservir.

```mermaid
flowchart LR
    A[Choix des disques] --> B{Méthode}
    B -->|HDD| C[Écrasement en plusieurs passes]
    B -->|SSD, clé USB| D[Effacement cryptographique]
    C & D --> E[Nouvelle table de partition et formatage]
    E --> F[Journal et rapport PDF]
```

| Méthode | Fonctionnement | Conseillée pour |
|---|---|---|
| Écrasement standard | Passes de données aléatoires puis de zéros | Disques durs mécaniques |
| Effacement cryptographique | Chiffrement LUKS du disque avec une clé abandonnée, puis remplissage aléatoire ou à zéro | SSD et mémoires flash |

Sur un SSD, la répartition de l’usure et l’espace réservé peuvent conserver des données hors d’atteinte de toute réécriture logicielle. Pour des données très sensibles, utilisez l’effacement matériel du fabricant ou la destruction physique.

## Comment utiliser l’outil

1. Sélectionnez un ou plusieurs disques. Ils sont traités en parallèle ; le disque système actif est signalé.
2. Choisissez la **méthode** et, pour l’écrasement, le nombre de passes.
3. Choisissez le **système de fichiers** (ext4, NTFS, VFAT), la **table de partition** (MBR ou GPT) et le libellé.
4. Lancez l’effacement et confirmez.
5. Attendez la fin avant de débrancher, puis exportez le journal en PDF si vous devez en garder la preuve.

Un **formatage seul** est aussi proposé : il n’efface pas les données de façon sécurisée.

## Mode live et mode installé

| | Live (`code/`) | Installé (`code_installer/`) |
|---|---|---|
| Usage | Intervention sur la machine à effacer | Station fixe recevant des disques |
| Effacement et formatage | Utilisateur | Utilisateur |
| Journaux (export, purge) | Utilisateur | Administrateur |
| Arrêt et redémarrage | Utilisateur | Administrateur |

Le panneau d’administration de la version installée demande de définir un mot de passe (**8 caractères minimum**) au premier accès. Il affiche aussi le nombre de supports blanchis, leur historique, et règle le nombre de passes par défaut.

**Mode live**

<div style="display: flex; align-items: center;">
  <img src="./img/gui.png" alt="GUI" width="600" style="margin-right: 20px;">
</div>

**Mode installé**

<div style="display: flex; align-items: center;">
  <img src="./img/gui_installer.png" alt="GUI" width="600" style="margin-right: 20px;">
</div>

## Installation

### ISO prête à l’emploi

- [**Télécharger e-Broyeur-v7.3-64bits.iso**](https://archive.org/download/Bolo101softwares/e-Broyeur-v7.3-64bits.iso)
- [**Télécharger e-Broyeur-v7.3-32bits.iso**](https://archive.org/download/Bolo101softwares/e-Broyeur-v7.3-32bits.iso)

Empreintes SHA-256 :

```text
e-Broyeur-v7.3-64bits.iso : 1c857ce0065950a71376faa8e72e1a58b7021458393454ea357c371c60484e16
e-Broyeur-v7.3-32bits.iso : 171bcf31235018cf79e6e1e2eb30962f165970a029533962decff0ebba4f28c8
```

**Vérification.** Gardez la ligne du fichier téléchargé. Avant de copier une image sur une clé, vérifiez qu’elle n’a été ni altérée ni tronquée pendant le téléchargement. Lancez la commande dans le dossier où se trouve le fichier.

Sous Linux, la réponse attendue est `OK` :

```bash
echo "1c857ce0065950a71376faa8e72e1a58b7021458393454ea357c371c60484e16  e-Broyeur-v7.3-64bits.iso" | sha256sum -c
echo "171bcf31235018cf79e6e1e2eb30962f165970a029533962decff0ebba4f28c8  e-Broyeur-v7.3-32bits.iso" | sha256sum -c
```

Sous Windows (PowerShell), la réponse attendue est `True` :

```powershell
(Get-FileHash e-Broyeur-v7.3-64bits.iso -Algorithm SHA256).Hash -eq "1c857ce0065950a71376faa8e72e1a58b7021458393454ea357c371c60484e16"
(Get-FileHash e-Broyeur-v7.3-32bits.iso -Algorithm SHA256).Hash -eq "171bcf31235018cf79e6e1e2eb30962f165970a029533962decff0ebba4f28c8"
```

Si la vérification échoue, n’utilisez pas l’image et téléchargez-la de nouveau.

### Construire l’ISO
```bash
git clone https://github.com/Bolo101/e-Broyeur.git
cd e-Broyeur
```

```bash
# depuis la racine du dépôt
make          # 64 bits
make 32       # 32 bits (mode live seul)
make all-iso  # les deux
make clean
```
```bash
# /dev/sdX : la clé USB (vérifiez avec lsblk, son contenu sera effacé)
sudo dd if=e-Broyeur-v7.3-64bits.iso of=/dev/sdX bs=4M status=progress conv=fsync
```

Les images 64 bits protègent le menu GRUB : le démarrage normal est libre, mais toute modification des options demande un mot de passe aléatoire, généré à la construction et conservé nulle part. L’image 32 bits utilise `syslinux` sans mot de passe, avec la modification des options bloquée. Elle repose sur Debian 11, qui n’est plus maintenue.

### Paquet Debian
```bash
./build-deb.sh
sudo apt install ./ebroyeur_7.3_all.deb
```

`sudo broyeur` lance la variante live, `sudo broyeur-installer` la variante avec administration protégée.

## Clés USB et performances

⚠️ **AVERTISSEMENT DE PERFORMANCE POUR CLÉS USB**

Le noyau Linux marque souvent à tort les clés USB comme des périphériques rotatifs, ce qui peut fortement impacter les performances pendant les opérations d’effacement. Il s’agit d’un problème connu affectant les périphériques de stockage USB.

**Pour corriger ce problème lorsque vous n’utilisez PAS l’ISO personnalisé**, créez la règle udev suivante :

Cette règle est disponible sur Stack Exchange : [Solution sur Stack Exchange](https://unix.stackexchange.com/questions/439109/set-usb-flash-drive-as-non-rotational-drive)

1. Créez le fichier `/etc/udev/rules.d/usb-flash.rules` avec les privilèges root :
```bash
sudo nano /etc/udev/rules.d/usb-flash.rules
```

2. Ajoutez le contenu suivant :

```bash
# Essayer de détecter les clés USB et les définir comme non rotatives
# cf. https://mpdesouza.com/blog/kernel-adventures-are-usb-sticks-rotational-devices/

# Le périphérique est déjà marqué comme non rotatif, on l’ignore
ATTR{queue/rotational}=="0", GOTO="skip"

# Le périphérique a une certaine prise en charge de la file d’attente, il s’agit probablement d’un HDD
ATTRS{queue_type}!="none", GOTO="skip"

# Basculer le bit rotatif sur ce périphérique amovible et signaler la correspondance
ATTR{removable}=="1", SUBSYSTEM=="block", SUBSYSTEMS=="usb", ACTION=="add", ATTR{queue/rotational}="0"
ATTR{removable}=="1", SUBSYSTEM=="block", SUBSYSTEMS=="usb", ACTION=="add", RUN+="/bin/beep -f 70 -r 2"

LABEL="skip"
```

3. Rechargez les règles udev et redémarrez le service udev :
```bash
sudo udevadm control --reload-rules
sudo systemctl restart systemd-udevd
```

4. Rebranchez vos clés USB pour appliquer les nouvelles règles.

**Remarque** : les images ISO personnalisées incluent déjà ces règles d’optimisation.

## Structure

```text
code/             variante live
code_installer/   variante avec administration
makefile          construction des ISO
iso/              scripts de construction (32 et 64 bits)
build-deb.sh      paquet Debian
```

## Licence

Copyright © Bolo101

Ce projet est un logiciel libre distribué sous la [GNU General Public License](https://www.gnu.org/licenses/gpl-3.0.fr.html), version 3 ou toute version ultérieure (`GPL-3.0-or-later`). Vous pouvez l'utiliser, l'étudier, le modifier, le redistribuer et le vendre. Toute version modifiée que vous distribuez doit rester sous la même licence, avec son code source. Ce logiciel est fourni sans aucune garantie. Voir le fichier `LICENSE`.

Les logiciels tiers conservent leur propre licence.

![GPL v3](https://www.gnu.org/graphics/gplv3-88x31.png)
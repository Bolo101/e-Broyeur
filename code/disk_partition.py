import logging
import os
from utils import run_command
import sys
import time
from subprocess import CalledProcessError
from typing import Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Limite MBR : 2^32 secteurs adressables (LBA 32 bits)
MBR_MAX_SECTORS = 2 ** 32


class PartitionTableError(ValueError):
    """Table de partitions incompatible avec la taille du disque."""


def _read_int(path: str) -> Optional[int]:
    try:
        with open(path, "r") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return None


def get_disk_geometry(disk: str) -> Optional[tuple]:
    """Retourne (taille_en_octets, taille_secteur_logique) ou None si indéterminable."""
    name = disk.replace('/dev/', '')
    sectors_512 = _read_int(f"/sys/block/{name}/size")   # toujours exprimé en secteurs de 512 o
    sector_size = _read_int(f"/sys/block/{name}/queue/logical_block_size") or 512
    if not sectors_512:
        return None
    return sectors_512 * 512, sector_size


def check_partition_table_compat(disk: str, partition_table: str) -> Optional[str]:
    """
    Vérifie que la table de partitions choisie supporte la taille du disque.
    Retourne None si tout est OK (aucun message), sinon un message d'erreur.
    """
    if partition_table.lower() != "mbr":
        return None  # GPT : pas de limite pratique

    geometry = get_disk_geometry(disk)
    if geometry is None:
        return None  # taille inconnue : on ne bloque pas

    size_bytes, sector_size = geometry
    max_bytes = MBR_MAX_SECTORS * sector_size
    if size_bytes <= max_bytes:
        return None

    def fmt(n: int) -> str:
        return f"{n / 1e12:.1f}".replace(".", ",") + " To"

    return (f"Incompatibilité : le disque {disk.replace('/dev/', '')} ({fmt(size_bytes)}) "
            f"dépasse la limite du MBR ({fmt(max_bytes)}, secteurs de {sector_size} octets). "
            f"Veuillez choisir GPT.")


def get_partition_name(disk_name: str) -> str:
    """
    Retourne le nom de la première partition pour un disque donné.
    Gère NVMe (nvme0n1 -> nvme0n1p1) et disques standards (sda -> sda1).
    """
    disk_name = disk_name.replace('/dev/', '')
    if disk_name[-1].isdigit():   # nvme0n1, mmcblk0
        return f"{disk_name}p1"
    return f"{disk_name}1"


def partition_disk(disk: str, partition_table: str = "mbr") -> None:
    """
    Partitionne le disque avec la table de partitions choisie.
    partition_table : "mbr" (msdos) ou "gpt". Défaut : "mbr".
    Gère correctement les disques NVMe et standards.
    """
    table = "msdos" if partition_table.lower() == "mbr" else "gpt"
    disk_name = disk.replace('/dev/', '')

    error = check_partition_table_compat(disk_name, partition_table)
    if error:
        logging.error(error)
        raise PartitionTableError(error)

    print(f"Partitionnement de {disk_name} avec table {partition_table.upper()}...")

    try:
        # Création de la table de partitions
        run_command(["parted", f"/dev/{disk_name}", "--script", "mklabel", table])

        # Partition primaire occupant 100% du disque
        run_command(["parted", f"/dev/{disk_name}", "--script", "mkpart", "primary", "1Mib", "100%"])

        # Informer le noyau
        run_command(["partprobe", f"/dev/{disk_name}"])

        time.sleep(2)

        print(f"Disque {disk_name} partitionné avec succès ({partition_table.upper()}).")

    except FileNotFoundError:
        logging.error("Erreur : commande `parted` introuvable.")
        sys.exit(2)
    except CalledProcessError as e:
        logging.error(f"Erreur : échec du partitionnement de {disk} : {e}")
        sys.exit(1)
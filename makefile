# Construction des ISO de e-Broyeur (à lancer depuis la racine)
# sudo seulement si l'on n'est pas déjà root
SUDO := $(if $(filter 0,$(shell id -u)),,sudo)

.PHONY: all 32 all-iso clean help
.NOTPARALLEL:

all:
	cd iso/iso-64-bits && $(SUDO) bash forgeIso64.sh

32:
	cd iso/iso-32-bits && $(SUDO) bash forgeIso32.sh

all-iso: all 32

clean:
	$(SUDO) rm -rf iso/iso-64-bits/debian-live-build iso/iso-32-bits/debian-live-build

help:
	@echo "make          ISO 64 bits"
	@echo "make 32       ISO 32 bits"
	@echo "make all-iso  les deux ISO"
	@echo "make clean    supprime les dossiers de construction"

.DEFAULT:
	@echo "Commande inconnue : '$@'"
	@$(MAKE) help
	@false
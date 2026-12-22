#!/bin/bash
set -e
cd "$(dirname "$0")"
VERSION=7.2
B=$(mktemp -d)
trap 'rm -rf "$B"' EXIT
chmod 755 "$B"
mkdir -p "$B/DEBIAN" "$B/usr/bin" "$B/usr/lib/ebroyeur/live" "$B/usr/lib/ebroyeur/installer" \
         "$B/usr/share/applications" "$B/usr/share/polkit-1/actions"

cp code/*.py "$B/usr/lib/ebroyeur/live/"
cp code_installer/*.py "$B/usr/lib/ebroyeur/installer/"

printf '#!/bin/sh\nexec python3 /usr/lib/ebroyeur/live/main.py "$@"\n' > "$B/usr/bin/broyeur"
printf '#!/bin/sh\nexec python3 /usr/lib/ebroyeur/installer/main.py "$@"\n' > "$B/usr/bin/broyeur-installer"
chmod 755 "$B/usr/bin/"*

cat > "$B/DEBIAN/control" << EOF
Package: ebroyeur
Version: $VERSION
Architecture: all
Maintainer: Votre Nom <vous@example.com>
Depends: python3, python3-tk, pkexec, parted, cryptsetup-bin, dmsetup, util-linux, udev, e2fsprogs, dosfstools, ntfs-3g
Description: Borne de blanchiment e-Broyeur
EOF

cat > "$B/usr/share/applications/ebroyeur.desktop" << 'EOF'
[Desktop Entry]
Type=Application
Name=e-Broyeur
Comment=Effacement sécurisé de disques
Exec=pkexec /usr/bin/broyeur
Categories=System;
EOF

cat > "$B/usr/share/polkit-1/actions/local.ebroyeur.policy" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<policyconfig>
  <action id="local.ebroyeur.run">
    <message>Authentification requise pour lancer e-Broyeur</message>
    <defaults>
      <allow_any>auth_admin</allow_any>
      <allow_inactive>auth_admin</allow_inactive>
      <allow_active>auth_admin</allow_active>
    </defaults>
    <annotate key="org.freedesktop.policykit.exec.path">/usr/bin/broyeur</annotate>
    <annotate key="org.freedesktop.policykit.exec.allow_gui">true</annotate>
  </action>
</policyconfig>
EOF

dpkg-deb --build --root-owner-group "$B" "ebroyeur_${VERSION}_all.deb"
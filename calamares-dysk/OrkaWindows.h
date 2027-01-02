/* OrkaLinux: instalacja obok Windowsa. Calamares chowa kartę "Zainstaluj obok"
   bez słowa, więc tu jest sprawdzenie, czemu nie można, i opis, co zrobić.
   SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef ORKAWINDOWS_H
#define ORKAWINDOWS_H

#include <QStringList>

class Device;
class Partition;

namespace OrkaWindows
{
enum Block
{
    None,
    BitLocker,  // zaszyfrowanej partycji nie da się zmniejszyć
    Hibernated,  // "szybkie uruchamianie": Windows nie jest naprawdę wyłączony
    NoSpace,
    NeedUefi,  // pendrive ruszył w trybie BIOS, a dysk jest pod UEFI
    NeedBios  // odwrotnie
};

bool isHibernated( const Partition* partition );

Block reason( Device* device, bool canBeResized, bool hasEfiPartition );

QStringList describe( Block block );

QString replaceText( bool hasFreeSpace );

QStringList alongsideTexts();

QString gigabytes( qint64 bytes );
}  // namespace OrkaWindows

#endif

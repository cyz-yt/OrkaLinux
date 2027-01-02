/* OrkaLinux: instalacja obok Windowsa (opis w OrkaWindows.h).
   SPDX-License-Identifier: GPL-3.0-or-later */
#include "core/OrkaWindows.h"

#include "core/KPMHelpers.h"
#include "core/PartUtils.h"

#include "partition/PartitionIterator.h"
#include "utils/Logger.h"
#include "utils/Retranslator.h"

#include <kpmcore/core/device.h>
#include <kpmcore/core/partition.h>
#include <kpmcore/core/partitiontable.h>
#include <kpmcore/fs/filesystem.h>

#include <QHash>
#include <QMap>
#include <QMutex>
#include <QProcess>

using Calamares::Partition::PartitionIterator;

namespace OrkaWindows
{

bool
isHibernated( const Partition* partition )
{
    if ( !partition || partition->fileSystem().type() != FileSystem::Ntfs )
    {
        return false;
    }

    static QMutex mutex;
    static QHash< QString, bool > known;
    QMutexLocker lock( &mutex );
    const QString path = partition->partitionPath();
    if ( known.contains( path ) )
    {
        return known.value( path );
    }

    QProcess cat;
    cat.setStandardErrorFile( QProcess::nullDevice() );
    cat.start( "ntfscat", { "-f", path, "hiberfil.sys" } );
    QByteArray head;
    while ( head.size() < 4 && cat.waitForReadyRead( 10000 ) )
    {
        head += cat.read( 4 - head.size() );
    }
    cat.kill();
    cat.waitForFinished( 3000 );

    const bool asleep = head.toLower() == "hibr";
    cDebug() << "OrkaWindows:" << path << ( asleep ? "is hibernated" : "is not hibernated" );
    known.insert( path, asleep );
    return asleep;
}

Block
reason( Device* device, bool canBeResized, bool hasEfiPartition )
{
    bool bitlocker = false;
    bool ntfs = false;
    bool hibernated = false;
    bool biosBoot = false;
    for ( auto it = PartitionIterator::begin( device ); it != PartitionIterator::end( device ); ++it )
    {
        const bool big = ( *it )->capacity() > 8LL * 1024 * 1024 * 1024;
        const auto type = ( *it )->fileSystem().type();
        bitlocker |= big && type == FileSystem::BitLocker;
        ntfs |= big && type == FileSystem::Ntfs;
        hibernated |= big && isHibernated( *it );
        biosBoot |= bool( ( *it )->activeFlags() & KPM_PARTITION_FLAG( BiosGrub ) );
    }
    if ( !bitlocker && !ntfs )
    {
        return None;
    }
    if ( PartUtils::isEfiSystem() )
    {
        if ( !hasEfiPartition )
        {
            return NeedBios;
        }
    }
    else if ( device->partitionTable() && device->partitionTable()->type() == PartitionTable::gpt && !biosBoot )
    {
        return NeedUefi;
    }
    if ( canBeResized )
    {
        return None;
    }
    return bitlocker ? BitLocker : hibernated ? Hibernated : NoSpace;
}

static QString
language()
{
    return Calamares::translatorLocaleName().name.left( 2 );
}

QStringList
describe( Block block )
{
    static const QMap< QString, QStringList > texts {
        { "en",
          { "Can't install next to Windows yet: its drive is encrypted (BitLocker)",
            "Windows 11 often turns encryption on by itself, without asking. "
            "In Windows, open Settings > Privacy & security > Device encryption and turn it off (on Windows Pro: "
            "\"Manage BitLocker\"). Wait until it finishes decrypting, hold Shift and click Shut down, then start the "
            "installer again.",
            "Can't install next to Windows yet: it isn't fully shut down",
            "Fast startup leaves Windows asleep, and changing the disk now could damage your files. Start Windows, "
            "hold Shift and click Shut down, then start the installer again.",
            "Can't install next to Windows: not enough free space",
            "The Windows drive needs at least 20 GB free. Make some room in Windows, then start the installer again.",
            "Can't install next to Windows: the USB stick started in BIOS mode",
            "This disk uses UEFI. Restart the computer, open the boot menu and pick the USB stick with \"UEFI\" in its "
            "name.",
            "Can't install next to Windows: the USB stick started in UEFI mode",
            "Windows on this disk starts in BIOS mode. Restart the computer, open the boot menu and pick the USB stick "
            "without \"UEFI\" in its name." } },
        { "pl",
          { "Na razie nie da się zainstalować obok Windowsa: jego dysk jest zaszyfrowany (BitLocker)",
            "Windows 11 często sam włącza szyfrowanie i o tym nie mówi. "
            "W Windowsie otwórz Ustawienia > Prywatność i zabezpieczenia > Szyfrowanie urządzenia i wyłącz je (w "
            "Windows Pro: „Zarządzaj funkcją BitLocker”). Poczekaj, aż skończy odszyfrowywać, kliknij Zamknij z "
            "wciśniętym Shiftem i uruchom instalator jeszcze raz.",
            "Na razie nie da się zainstalować obok Windowsa: nie jest do końca wyłączony",
            "Przez szybkie uruchamianie Windows jest tylko uśpiony i zmiany na dysku mogłyby uszkodzić twoje pliki. "
            "Włącz Windowsa, kliknij Zamknij z wciśniętym Shiftem i uruchom instalator jeszcze raz.",
            "Nie da się zainstalować obok Windowsa: za mało wolnego miejsca",
            "Na dysku z Windowsem musi być co najmniej 20 GB wolnego. Zrób trochę miejsca w Windowsie i uruchom "
            "instalator jeszcze raz.",
            "Nie da się zainstalować obok Windowsa: pendrive ruszył w trybie BIOS",
            "Ten dysk działa z UEFI. Uruchom komputer ponownie, otwórz menu startowe i wybierz pendrive'a z „UEFI” w "
            "nazwie.",
            "Nie da się zainstalować obok Windowsa: pendrive ruszył w trybie UEFI",
            "Windows na tym dysku uruchamia się w trybie BIOS. Uruchom komputer ponownie, otwórz menu startowe i "
            "wybierz pendrive'a bez „UEFI” w nazwie." } },
        { "de",
          { "Neben Windows geht es noch nicht: Das Laufwerk ist verschlüsselt (BitLocker)",
            "Windows 11 schaltet die Verschlüsselung oft von selbst ein, ohne zu fragen. "
            "Öffne in Windows Einstellungen > Datenschutz und Sicherheit > Geräteverschlüsselung und schalte sie aus "
            "(bei Windows Pro: „BitLocker verwalten“). Warte, bis alles entschlüsselt ist, klicke mit gedrückter "
            "Umschalttaste auf Herunterfahren und starte das Installationsprogramm neu.",
            "Neben Windows geht es noch nicht: Es ist nicht ganz heruntergefahren",
            "Durch den Schnellstart schläft Windows nur, und Änderungen an der Festplatte könnten deine Dateien "
            "beschädigen. Starte Windows, klicke mit gedrückter Umschalttaste auf Herunterfahren und starte das "
            "Installationsprogramm neu.",
            "Neben Windows geht es nicht: zu wenig freier Platz",
            "Auf dem Windows-Laufwerk müssen mindestens 20 GB frei sein. Schaffe in Windows Platz und starte das "
            "Installationsprogramm neu.",
            "Neben Windows geht es nicht: Der USB-Stick wurde im BIOS-Modus gestartet",
            "Diese Festplatte nutzt UEFI. Starte den Computer neu, öffne das Bootmenü und wähle den USB-Stick mit "
            "„UEFI“ im Namen.",
            "Neben Windows geht es nicht: Der USB-Stick wurde im UEFI-Modus gestartet",
            "Windows auf dieser Festplatte startet im BIOS-Modus. Starte den Computer neu, öffne das Bootmenü und "
            "wähle den USB-Stick ohne „UEFI“ im Namen." } },
        { "fr",
          { "Pas encore possible à côté de Windows : son disque est chiffré (BitLocker)",
            "Windows 11 active souvent le chiffrement tout seul, sans demander. "
            "Dans Windows, ouvre Paramètres > Confidentialité et sécurité > Chiffrement de l'appareil et désactive-le "
            "(sur Windows Pro : « Gérer BitLocker »). Attends la fin du déchiffrement, clique sur Arrêter en "
            "maintenant Maj, puis relance l'installateur.",
            "Pas encore possible à côté de Windows : il n'est pas complètement éteint",
            "Avec le démarrage rapide, Windows est seulement en veille, et modifier le disque pourrait abîmer tes "
            "fichiers. Démarre Windows, clique sur Arrêter en maintenant Maj, puis relance l'installateur.",
            "Impossible à côté de Windows : pas assez d'espace libre",
            "Il faut au moins 20 Go libres sur le disque de Windows. Fais de la place dans Windows, puis relance "
            "l'installateur.",
            "Impossible à côté de Windows : la clé USB a démarré en mode BIOS",
            "Ce disque utilise l'UEFI. Redémarre l'ordinateur, ouvre le menu de démarrage et choisis la clé USB avec "
            "« UEFI » dans son nom.",
            "Impossible à côté de Windows : la clé USB a démarré en mode UEFI",
            "Windows démarre en mode BIOS sur ce disque. Redémarre l'ordinateur, ouvre le menu de démarrage et choisis "
            "la clé USB sans « UEFI » dans son nom." } },
        { "es",
          { "Todavía no se puede instalar junto a Windows: su disco está cifrado (BitLocker)",
            "Windows 11 suele activar el cifrado por su cuenta, sin preguntar. "
            "En Windows, abre Configuración > Privacidad y seguridad > Cifrado de dispositivo y desactívalo (en "
            "Windows Pro: «Administrar BitLocker»). Espera a que termine de descifrar, pulsa Apagar con Mayús "
            "presionada y abre el instalador otra vez.",
            "Todavía no se puede instalar junto a Windows: no está apagado del todo",
            "Con el inicio rápido Windows solo está dormido, y cambiar el disco ahora podría dañar tus archivos. Inicia "
            "Windows, pulsa Apagar con Mayús presionada y abre el instalador otra vez.",
            "No se puede instalar junto a Windows: falta espacio libre",
            "El disco de Windows necesita al menos 20 GB libres. Haz sitio en Windows y abre el instalador otra vez.",
            "No se puede instalar junto a Windows: el USB arrancó en modo BIOS",
            "Este disco usa UEFI. Reinicia el ordenador, abre el menú de arranque y elige el USB con «UEFI» en el "
            "nombre.",
            "No se puede instalar junto a Windows: el USB arrancó en modo UEFI",
            "Windows arranca en modo BIOS en este disco. Reinicia el ordenador, abre el menú de arranque y elige el USB "
            "sin «UEFI» en el nombre." } },
        { "it",
          { "Per ora non si può installare accanto a Windows: il suo disco è crittografato (BitLocker)",
            "Windows 11 spesso attiva la crittografia da solo, senza chiedere. "
            "In Windows apri Impostazioni > Privacy e sicurezza > Crittografia dispositivo e disattivala (su Windows "
            "Pro: \"Gestisci BitLocker\"). Aspetta che finisca di decifrare, fai clic su Arresta il sistema tenendo "
            "premuto Maiusc e riapri il programma di installazione.",
            "Per ora non si può installare accanto a Windows: non è spento del tutto",
            "Con l'avvio rapido Windows è solo sospeso, e modificare il disco adesso potrebbe danneggiare i tuoi file. "
            "Avvia Windows, fai clic su Arresta il sistema tenendo premuto Maiusc e riapri il programma di "
            "installazione.",
            "Non si può installare accanto a Windows: spazio libero insufficiente",
            "Sul disco di Windows servono almeno 20 GB liberi. Fai un po' di spazio in Windows e riapri il programma di "
            "installazione.",
            "Non si può installare accanto a Windows: la chiavetta è partita in modalità BIOS",
            "Questo disco usa UEFI. Riavvia il computer, apri il menu di avvio e scegli la chiavetta con \"UEFI\" nel "
            "nome.",
            "Non si può installare accanto a Windows: la chiavetta è partita in modalità UEFI",
            "Windows su questo disco parte in modalità BIOS. Riavvia il computer, apri il menu di avvio e scegli la "
            "chiavetta senza \"UEFI\" nel nome." } },
        { "pt",
          { "Ainda não dá para instalar ao lado do Windows: o disco dele está criptografado (BitLocker)",
            "O Windows 11 costuma ligar a criptografia sozinho, sem perguntar. "
            "No Windows, abra Configurações > Privacidade e segurança > Criptografia do dispositivo e desligue (no "
            "Windows Pro: \"Gerenciar o BitLocker\"). Espere terminar de descriptografar, clique em Desligar segurando "
            "Shift e abra o instalador de novo.",
            "Ainda não dá para instalar ao lado do Windows: ele não está totalmente desligado",
            "Com a inicialização rápida o Windows fica só dormindo, e mexer no disco agora pode danificar seus "
            "arquivos. Inicie o Windows, clique em Desligar segurando Shift e abra o instalador de novo.",
            "Não dá para instalar ao lado do Windows: falta espaço livre",
            "O disco do Windows precisa de pelo menos 20 GB livres. Libere espaço no Windows e abra o instalador de "
            "novo.",
            "Não dá para instalar ao lado do Windows: o pendrive iniciou no modo BIOS",
            "Este disco usa UEFI. Reinicie o computador, abra o menu de inicialização e escolha o pendrive com "
            "\"UEFI\" no nome.",
            "Não dá para instalar ao lado do Windows: o pendrive iniciou no modo UEFI",
            "O Windows deste disco inicia no modo BIOS. Reinicie o computador, abra o menu de inicialização e escolha o "
            "pendrive sem \"UEFI\" no nome." } },
        { "uk",
          { "Поки що не можна встановити поруч із Windows: його диск зашифровано (BitLocker)",
            "Windows 11 часто сама вмикає шифрування і не питає про це. "
            "У Windows відкрийте Параметри > Конфіденційність і безпека > Шифрування пристрою та вимкніть його (у "
            "Windows Pro: «Керування BitLocker»). Дочекайтеся кінця розшифрування, натисніть «Завершити роботу», "
            "утримуючи Shift, і запустіть встановлювач знову.",
            "Поки що не можна встановити поруч із Windows: систему не вимкнено повністю",
            "Через швидкий запуск Windows лише спить, і зміни на диску можуть пошкодити ваші файли. Запустіть Windows, "
            "натисніть «Завершити роботу», утримуючи Shift, і запустіть встановлювач знову.",
            "Не можна встановити поруч із Windows: замало вільного місця",
            "На диску з Windows має бути щонайменше 20 ГБ вільного місця. Звільніть місце у Windows і запустіть "
            "встановлювач знову.",
            "Не можна встановити поруч із Windows: флешка запустилася в режимі BIOS",
            "Цей диск працює з UEFI. Перезапустіть комп'ютер, відкрийте меню завантаження й виберіть флешку з «UEFI» у "
            "назві.",
            "Не можна встановити поруч із Windows: флешка запустилася в режимі UEFI",
            "Windows на цьому диску запускається в режимі BIOS. Перезапустіть комп'ютер, відкрийте меню завантаження й "
            "виберіть флешку без «UEFI» у назві." } },
    };
    if ( block == None )
    {
        return {};
    }
    return texts.value( language(), texts.value( "en" ) ).mid( 2 * ( int( block ) - 1 ), 2 );
}

QString
replaceText( bool hasFreeSpace )
{
    static const QMap< QString, QStringList > texts {
        { "en",
          { "Replace a partition",
            "The partition you pick is deleted with everything on it.",
            "Use free space or replace a partition",
            "Pick the free space on the bar below and nothing is deleted. A partition you pick is deleted with "
            "everything on it." } },
        { "pl",
          { "Zastąp partycję",
            "Wybrana partycja zniknie razem ze wszystkim, co na niej jest.",
            "Użyj wolnego miejsca albo zastąp partycję",
            "Wybierz na pasku poniżej wolne miejsce, a nic nie zniknie. Wybrana partycja znika razem ze wszystkim, co "
            "na niej jest." } },
        { "de",
          { "Partition ersetzen",
            "Die gewählte Partition wird mit allem, was darauf ist, gelöscht.",
            "Freien Platz nutzen oder Partition ersetzen",
            "Wähle unten auf dem Balken den freien Platz, dann wird nichts gelöscht. Eine gewählte Partition wird mit "
            "allem darauf gelöscht." } },
        { "fr",
          { "Remplacer une partition",
            "La partition choisie est effacée avec tout son contenu.",
            "Utiliser l'espace libre ou remplacer une partition",
            "Choisis l'espace libre sur la barre du bas et rien n'est effacé. Une partition choisie est effacée avec "
            "tout son contenu." } },
        { "es",
          { "Reemplazar una partición",
            "La partición que elijas se borra con todo lo que tenga.",
            "Usar espacio libre o reemplazar una partición",
            "Elige el espacio libre en la barra de abajo y no se borra nada. Una partición elegida se borra con todo lo "
            "que tenga." } },
        { "it",
          { "Sostituisci una partizione",
            "La partizione scelta viene eliminata con tutto quello che contiene.",
            "Usa lo spazio libero o sostituisci una partizione",
            "Scegli lo spazio libero sulla barra in basso e non si elimina nulla. Una partizione scelta viene eliminata "
            "con tutto il contenuto." } },
        { "pt",
          { "Substituir uma partição",
            "A partição escolhida é apagada com tudo o que há nela.",
            "Usar espaço livre ou substituir uma partição",
            "Escolha o espaço livre na barra abaixo e nada é apagado. Uma partição escolhida é apagada com tudo o que "
            "há nela." } },
        { "uk",
          { "Замінити розділ",
            "Вибраний розділ буде видалено з усім, що на ньому є.",
            "Використати вільне місце або замінити розділ",
            "Виберіть вільне місце на смузі внизу, і нічого не зникне. Вибраний розділ видаляється з усім, що на "
            "ньому є." } },
    };
    const QStringList t = texts.value( language(), texts.value( "en" ) );
    const int n = hasFreeSpace ? 2 : 0;
    return QString( "<strong>%1</strong><br/>%2" ).arg( t[ n ], t[ n + 1 ] );
}

QStringList
alongsideTexts()
{
    static const QMap< QString, QStringList > texts {
        { "en",
          { "Drag the circle to choose how much space each system gets",
            "To shrink a different partition, click it on the top bar.",
            "%1 keeps %2 (%3 free) and OrkaLinux gets %4." } },
        { "pl",
          { "Przesuń kółko i wybierz, ile miejsca dostanie każdy system",
            "Żeby zmniejszyć inną partycję, kliknij ją na górnym pasku.",
            "%1 zostaje z %2 (wolne: %3), a OrkaLinux dostaje %4." } },
        { "de",
          { "Zieh den Kreis und wähle, wie viel Platz jedes System bekommt",
            "Um eine andere Partition zu verkleinern, klicke sie oben auf dem Balken an.",
            "%1 behält %2 (%3 frei), OrkaLinux bekommt %4." } },
        { "fr",
          { "Fais glisser le cercle pour choisir l'espace de chaque système",
            "Pour réduire une autre partition, clique dessus sur la barre du haut.",
            "%1 garde %2 (%3 libres) et OrkaLinux reçoit %4." } },
        { "es",
          { "Arrastra el círculo para elegir cuánto espacio tiene cada sistema",
            "Para reducir otra partición, haz clic en ella en la barra de arriba.",
            "%1 se queda con %2 (%3 libres) y OrkaLinux recibe %4." } },
        { "it",
          { "Trascina il cerchio per scegliere quanto spazio ha ogni sistema",
            "Per ridurre un'altra partizione, fai clic su di essa nella barra in alto.",
            "%1 mantiene %2 (%3 liberi) e OrkaLinux riceve %4." } },
        { "pt",
          { "Arraste o círculo para escolher quanto espaço cada sistema recebe",
            "Para reduzir outra partição, clique nela na barra de cima.",
            "%1 fica com %2 (%3 livres) e o OrkaLinux recebe %4." } },
        { "uk",
          { "Перетягніть кружечок і виберіть, скільки місця отримає кожна система",
            "Щоб зменшити інший розділ, натисніть його на верхній смузі.",
            "Для %1 залишається %2 (вільно %3), а OrkaLinux отримує %4." } },
    };
    return texts.value( language(), texts.value( "en" ) );
}

QString
gigabytes( qint64 bytes )
{
    const QString unit = language() == "fr" ? "Go" : language() == "uk" ? "ГБ" : "GB";
    return QString( "%1 %2" ).arg( qRound64( bytes / ( 1024.0 * 1024 * 1024 ) ) ).arg( unit );
}

}  // namespace OrkaWindows

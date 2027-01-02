import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = Path(sys.argv[1]) / "src/modules/partition"


def edit(name, *changes):
    path = MOD / name
    text = path.read_text(encoding="utf-8")
    for old, new in changes:
        if text.count(old) != 1:
            sys.exit(f"{name}: {text.count(old)} trafień zamiast 1: {old[:70]!r}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def function(name, header, body):
    path = MOD / name
    text = path.read_text(encoding="utf-8")
    if text.count(header) != 1:
        sys.exit(f"{name}: brak {header!r}")
    start = text.index("\n{\n", text.index(header))
    end = text.index("\n}\n", start)
    path.write_text(text[:start] + "\n{\n" + body.strip("\n") + text[end:], encoding="utf-8")


for f in ("gui/OrkaCard.h", "gui/OrkaCard.cpp", "core/OrkaWindows.h", "core/OrkaWindows.cpp"):
    shutil.copy(HERE / Path(f).name, MOD / f)
edit("CMakeLists.txt", ("            gui/ListPhysicalVolumeWidgetItem.cpp\n",
                        "            gui/ListPhysicalVolumeWidgetItem.cpp\n            gui/OrkaCard.cpp\n"),
     ("            core/PartUtils.cpp\n", "            core/PartUtils.cpp\n            core/OrkaWindows.cpp\n"))

edit("core/PartUtils.cpp",
     ('#include "core/KPMHelpers.h"\n', '#include "core/KPMHelpers.h"\n#include "core/OrkaWindows.h"\n'),
     ("    if ( availableStorageB > advisedStorageB )\n",
      "    if ( availableStorageB > advisedStorageB && OrkaWindows::isHibernated( candidate ) )\n    {\n"
      '        cDebug() << o << "Can not resize" << convenienceName( candidate ) << ", Windows is hibernated.";\n'
      "        return false;\n    }\n"
      "    if ( availableStorageB > advisedStorageB )\n"))
edit("gui/EditExistingPartitionDialog.cpp",
     ('#include "core/PartUtils.h"\n', '#include "core/OrkaWindows.h"\n#include "core/PartUtils.h"\n'),
     ("    m_partitionSizeController->setPartResizerWidget( widget, m_ui->formatRadioButton->isChecked() );\n",
      "    m_partitionSizeController->setPartResizerWidget( widget, m_ui->formatRadioButton->isChecked() );\n\n"
      "    const bool asleep = !m_ui->formatRadioButton->isChecked() && OrkaWindows::isHibernated( m_partition );\n"
      "    widget->setEnabled( !asleep );\n    m_ui->sizeSpinBox->setEnabled( !asleep );\n"
      "    m_ui->sizeSpinBox->setToolTip( asleep ? OrkaWindows::describe( OrkaWindows::Hibernated ).value( 1 ) : QString() );\n"))

edit("gui/ChoicePage.h",
     ("""namespace Calamares
{
namespace Widgets
{
class PrettyRadioButton;
}  // namespace Widgets
}  // namespace Calamares
""", "class OrkaCard;\nclass OrkaCardGrid;\nclass QHBoxLayout;\n"),
     ("    DeviceInfoWidget* m_deviceInfoWidget;\n",
      "    DeviceInfoWidget* m_deviceInfoWidget;\n\n    OrkaCardGrid* m_cards;\n"
      "    QHBoxLayout* m_optionsRow;\n    QLabel* m_title;\n    QLabel* m_subtitle;\n"
      "    QFrame* m_hint;\n    QLabel* m_hintTitle;\n    QLabel* m_hintText;\n"
      "    int m_block = 0;\n    bool m_hasFreeSpace = false;\n"),
     ("    void updateActionDescriptionsTr();\n", "    void updateActionDescriptionsTr();\n    void orkaDescribe();\n"))
path = MOD / "gui/ChoicePage.h"
path.write_text(path.read_text(encoding="utf-8").replace("Calamares::Widgets::PrettyRadioButton*", "OrkaCard*"),
                encoding="utf-8")

path = MOD / "gui/ChoicePage.cpp"
text = path.read_text(encoding="utf-8")
text, n = re.subn(r"\n    m_\w+Button->setIcon(?:Size)?\([^;]*;", "", text)
if n != 8:
    sys.exit(f"ChoicePage.cpp: {n} ikon zamiast 8")
text, n = re.subn(r"    m_itemsLayout->addWidget\( (m_\w+Button) \);", r"    m_cards->addWidget( \1 );", text)
if n != 4:
    sys.exit(f"ChoicePage.cpp: {n} kart zamiast 4")
text, n = re.subn(r"( +)(m_\w+Button)->addOptionsComboBox\( (\w+) \);",
                  r"\1m_optionsRow->addWidget( \3 );\n\1\2->addOptionsComboBox( \3 );", text)
if n != 3:
    sys.exit(f"ChoicePage.cpp: {n} list zamiast 3")
path.write_text(text, encoding="utf-8")

edit("gui/ChoicePage.cpp",
     ('#include "widgets/PrettyRadioButton.h"\n',
      '#include "core/OrkaWindows.h"\n#include "gui/OrkaCard.h"\n#include "partition/PartitionQuery.h"\n'),
     ("        applyActionChoice( m_config->installChoice() );\n    }\n\n    updateNextEnabled();\n",
      "        applyActionChoice( m_config->installChoice() );\n    }\n\n    updateNextEnabled();\n    orkaDescribe();\n"),
     ("        if ( ( *it )->isMounted() )\n        {\n            atLeastOneIsMounted = true;\n",
      "        if ( Calamares::Partition::isPartitionFreeSpace( *it ) && PartUtils::canBeReplaced( *it, o ) )\n"
      "        {\n            freeSpace = true;\n        }\n"
      "        if ( ( *it )->isMounted() )\n        {\n            atLeastOneIsMounted = true;\n"),
     ("    bool efiSystemPartitionFound = !m_core->efiSystemPartitions().isEmpty();\n",
      "    bool efiSystemPartitionFound = false;\n    for ( const auto* esp : m_core->efiSystemPartitions() )\n    {\n"
      "        const auto type = esp->fileSystem().type();\n"
      "        efiSystemPartitionFound |= type == FileSystem::Fat32 || type == FileSystem::Fat16 || type == FileSystem::Fat12;\n"
      "    }\n"),
     ("    bool isInactiveRAID = false;\n", "    bool isInactiveRAID = false;\n    bool freeSpace = false;\n"),
     ("    if ( tableType != PartitionTable::unknownTableType && !matchTableType )\n", """    const auto block = OrkaWindows::reason( currentDevice, atLeastOneCanBeResized, efiSystemPartitionFound );
    if ( block == OrkaWindows::NeedUefi )
    {
        force_uncheck( m_grp, m_alongsideButton );
        force_uncheck( m_grp, m_replaceButton );
    }
    m_block = block;
    m_hasFreeSpace = freeSpace;
    orkaDescribe();

    if ( tableType != PartitionTable::unknownTableType && !matchTableType )
"""),
     ('        cWarning() << "Invalid osprober count, labels and buttons not updated.";\n    }\n}\n',
      '        cWarning() << "Invalid osprober count, labels and buttons not updated.";\n    }\n'
      "    // przed wybraniem dysku kart jeszcze nie ma\n    if ( m_osproberEntriesCount >= 0 )\n    {\n"
      "        orkaDescribe();\n    }\n}\n"
      """
void
ChoicePage::orkaDescribe()
{
    m_replaceButton->setText( OrkaWindows::replaceText( m_hasFreeSpace ) );
    const QStringList hint = OrkaWindows::describe( OrkaWindows::Block( m_block ) );
    m_hintTitle->setText( hint.value( 0 ) );
    m_hintText->setText( hint.value( 1 ) );
    // po wyborze karty zostaje sam tytuł, bo podgląd dysku potrzebuje miejsca
    m_hintText->setVisible( !m_grp->checkedButton() );
    m_hint->setVisible( !hint.isEmpty() );
}
"""),
     ("using Calamares::Widgets::PrettyRadioButton;\n", """using PrettyRadioButton = OrkaCard;

/// Tytuł i podpis strony w ośmiu językach instalatora
static QStringList
orkaTexts()
{
    static const QMap< QString, QStringList > texts {
        { "en", { "Where should it go?", "Nothing on the disk changes until the last step." } },
        { "pl", { "Gdzie zainstalować?", "Do ostatniego kroku nic się na dysku nie zmieni." } },
        { "de", { "Wohin damit?", "Bis zum letzten Schritt ändert sich auf der Festplatte nichts." } },
        { "fr", { "Où l'installer ?", "Rien ne change sur le disque avant la dernière étape." } },
        { "es", { "¿Dónde lo instalamos?", "Nada cambia en el disco hasta el último paso." } },
        { "it", { "Dove lo installiamo?", "Sul disco non cambia nulla fino all'ultimo passaggio." } },
        { "pt", { "Onde instalar?", "Nada muda no disco até ao último passo." } },
        { "uk", { "Куди встановити?", "До останнього кроку на диску нічого не зміниться." } },
    };
    return texts.value( Calamares::translatorLocaleName().name.left( 2 ), texts.value( "en" ) );
}
"""),
     ("    QSize iconSize( Calamares::defaultIconSize().width() * 2, Calamares::defaultIconSize().height() * 2 );\n", ""),
     ("    Calamares::unmarginLayout( m_itemsLayout );\n", """    Calamares::unmarginLayout( m_itemsLayout );

    // Układ jak na pozostałych stronach: nagłówek, karty, a na dole podgląd dysku
    m_mainLayout->setContentsMargins( 34, 12, 34, 8 );
    m_mainLayout->setSpacing( 10 );
    m_title = new QLabel( this );
    m_title->setObjectName( "orkaTitle" );
    m_title->setAlignment( Qt::AlignHCenter );
    m_subtitle = new QLabel( this );
    m_subtitle->setObjectName( "orkaSubtitle" );
    m_subtitle->setAlignment( Qt::AlignHCenter );
    m_subtitle->setWordWrap( true );
    auto* header = new QVBoxLayout;
    header->setSpacing( 2 );
    header->addWidget( m_title );
    header->addWidget( m_subtitle );
    m_mainLayout->insertLayout( 0, header );

    m_itemsScrollArea->setFrameShape( QFrame::NoFrame );
    m_hint = new QFrame( this );
    m_hint->setObjectName( "orkaHint" );
    auto* hintLayout = new QVBoxLayout( m_hint );
    hintLayout->setContentsMargins( 16, 10, 16, 10 );
    hintLayout->setSpacing( 3 );
    m_hintTitle = new QLabel( m_hint );
    m_hintTitle->setObjectName( "orkaHintTitle" );
    m_hintText = new QLabel( m_hint );
    m_hintText->setObjectName( "orkaHintText" );
    for ( auto* label : { m_hintTitle, m_hintText } )
    {
        label->setWordWrap( true );
        label->setTextFormat( Qt::PlainText );
        hintLayout->addWidget( label );
    }
    m_hint->hide();
    m_rightLayout->insertWidget( m_rightLayout->indexOf( m_itemsScrollArea ), m_hint );
    m_cards = new OrkaCardGrid( this );
    m_itemsLayout->addWidget( m_cards );
    hLine->hide();
    m_rightLayout->setSpacing( 8 );

    // Szyfrowanie i swap w jednym wierszu pod kartami
    const int row = m_rightLayout->indexOf( m_encryptWidget );
    m_rightLayout->removeWidget( m_encryptWidget );
    m_optionsRow = new QHBoxLayout;
    m_optionsRow->setSpacing( 12 );
    m_optionsRow->addWidget( m_encryptWidget, 1 );
    m_rightLayout->insertLayout( row, m_optionsRow );

    auto* preview = new QFrame( this );
    preview->setObjectName( "orkaPreview" );
    m_rightLayout->removeWidget( m_selectLabel );
    m_rightLayout->removeItem( beforeAfterGridLayout );
    beforeAfterGridLayout->setParent( nullptr );
    beforeAfterGridLayout->setHorizontalSpacing( 14 );
    beforeAfterGridLayout->setVerticalSpacing( 6 );
    auto* previewLayout = new QVBoxLayout( preview );
    previewLayout->setContentsMargins( 16, 9, 16, 9 );
    previewLayout->setSpacing( 6 );
    previewLayout->addWidget( m_selectLabel );
    previewLayout->addLayout( beforeAfterGridLayout );
    m_rightLayout->addWidget( preview );
    m_selectLabel->hide();
"""),
     ("    m_previewBeforeFrame->setSizePolicy( QSizePolicy::Preferred, QSizePolicy::Expanding );\n"
      "    m_previewAfterFrame->setSizePolicy( QSizePolicy::Preferred, QSizePolicy::Expanding );\n",
      "    m_previewBeforeFrame->setSizePolicy( QSizePolicy::Preferred, QSizePolicy::Maximum );\n"
      "    m_previewAfterFrame->setSizePolicy( QSizePolicy::Preferred, QSizePolicy::Maximum );\n"),
     ("    m_drivesLayout->insertWidget( 0, bootInfoWidget );\n"
      "    m_drivesLayout->insertSpacing( 1, Calamares::defaultFontHeight() / 2 );\n", ""),
     ("    m_drivesLayout->addWidget( m_deviceInfoWidget );\n    m_drivesLayout->addStretch();\n",
      "    m_drivesLayout->addStretch();\n    m_drivesLayout->addWidget( bootInfoWidget );\n"
      "    m_drivesLayout->addWidget( m_deviceInfoWidget );\n    m_drivesLayout->setSpacing( 10 );\n"),
     ('    m_drivesLabel->setText( tr( "Select storage de&vice:", "@label" ) );\n',
      '    m_drivesLabel->setText( tr( "Select storage de&vice:", "@label" ) );\n'
      "    m_title->setText( orkaTexts().value( 0 ) );\n    m_subtitle->setText( orkaTexts().value( 1 ) );\n"))

edit("gui/BootInfoWidget.cpp",
     ("    m_bootIcon->setMargin( 0 );\n", "    m_bootIcon->hide();\n    m_bootIcon->setMargin( 0 );\n"),
     ('setText( "EFI " )', 'setText( "EFI" )'))
edit("gui/DeviceInfoWidget.cpp",
     ("    m_ptIcon->setMargin( 0 );\n", "    m_ptIcon->hide();\n    m_ptIcon->setMargin( 0 );\n"))

edit("gui/EncryptWidget.cpp",
     ("    setFixedHeight( m_ui->m_passphraseLineEdit->height() );  // Avoid jumping up and down\n",
      "    setFixedHeight( 38 );  // Avoid jumping up and down\n"),
     ("    m_ui->m_iconLabel->setFixedWidth( m_ui->m_iconLabel->height() );\n",
      "    m_ui->m_iconLabel->setFixedSize( 20, 20 );\n"
      "    m_ui->horizontalLayout->removeWidget( m_ui->m_iconLabel );\n"
      "    m_ui->horizontalLayout->insertWidget( m_ui->horizontalLayout->indexOf( m_ui->m_confirmLineEdit ) + 1, "
      "m_ui->m_iconLabel );\n"))

edit("gui/PartitionPage.cpp",
     ("    m_ui->setupUi( this );\n",
      "    m_ui->setupUi( this );\n    m_ui->verticalLayout->setContentsMargins( 34, 16, 34, 10 );\n"
      "    m_ui->verticalLayout->setSpacing( 10 );\n    m_ui->lvmButtonLayout->setContentsMargins( 0, 0, 0, 0 );\n"),
     ("        m_ui->retranslateUi( this );\n",
      "        m_ui->retranslateUi( this );\n"
      "        m_ui->createButton->setText( m_ui->createButton->text().remove( '_' ) );\n"))

edit("core/ColorUtils.cpp",
     ('"#2980b9"', '"#4a86c5"'), ('"#27ae60"', '"#45a184"'), ('"#c9ce3b"', '"#c7a04a"'),
     ('"#3daee9"', '"#62a9d8"'), ('"#9b59b6"', '"#a583c9"'),
     ('"#c0392b"', '"#7a5cff"'), ('"#f39c1f"', '"#4f6bff"'), ('"#f1b7bc"', '"#ff7ab8"'),
     ('"#fed999"', '"#ffc46b"'),
     ('"#777777"', '"#6b7199"'), ('"#aaaaaa"', '"#8a90b8"'), ('"#4d4151"', '"#6b7199"'))

BAR = """
    // przerwa między partycjami, końce całego paska zaokrąglone
    const bool last = x + width > rect_.right();
    const int gap = ( !last && width > 6 ) ? 2 : 0;
    const qreal radius = qMin( rect_.height() / 2.0, 6.0 );
    painter->setClipRect( x, rect_.y(), width - gap, rect_.height() );
    painter->setPen( Qt::NoPen );
"""
edit("gui/PartitionBarsView.cpp",
     ("static const int VIEW_HEIGHT = qMax( Calamares::defaultFontHeight() + 8,  // wins out with big fonts\n"
      "                                     int( Calamares::defaultFontHeight() * 0.6 ) + 22 );  // wins out with small fonts\n"
      "static constexpr int CORNER_RADIUS = 3;\n", "static constexpr int VIEW_HEIGHT = 18;\n"))
path = MOD / "gui/PartitionBarsView.cpp"
text = path.read_text(encoding="utf-8")
a = text.index("// The SELECTION_MARGIN is applied")
b = text.index("PartitionBarsView::PartitionBarsView(")
path.write_text(text[:a] + text[b:], encoding="utf-8")
function("gui/PartitionBarsView.cpp", "PartitionBarsView::drawSection(", """
    QColor color
        = index.isValid() ? index.data( Qt::DecorationRole ).value< QColor >() : ColorUtils::unknownDisklabelColor();
    const bool selectable = selectionMode() != QAbstractItemView::NoSelection && index.isValid();
    if ( selectable && m_hoveredIndex.isValid() && index == m_hoveredIndex && canBeSelected( index ) )
    {
        color = color.lighter( 120 );
    }
""" + BAR + """    painter->setBrush( color );
    painter->drawRoundedRect( rect_, radius, radius );

    if ( selectable && selectionModel() && !selectionModel()->selectedIndexes().isEmpty()
         && selectionModel()->selectedIndexes().first() == index )
    {
        painter->setPen( QPen( Qt::white, 2 ) );
        painter->setBrush( Qt::NoBrush );
        painter->drawRoundedRect( QRectF( x + 2, rect_.y() + 2, width - gap - 4, rect_.height() - 4 ), 4, 4 );
    }""")

edit("gui/PartitionSplitterWidget.cpp", ("static const int CORNER_RADIUS = 3;\n", ""))
path = MOD / "gui/PartitionSplitterWidget.cpp"
text = path.read_text(encoding="utf-8")
if text.count('"#c0392b"') != 2 or text.count("Qt::black") != 2:
    sys.exit("PartitionSplitterWidget.cpp: inne kolory niż w 3.3.14")
path.write_text(text.replace('"#c0392b"', '"#7a5cff"').replace("Qt::black", "Qt::white"), encoding="utf-8")
function("gui/PartitionSplitterWidget.cpp", "PartitionSplitterWidget::drawSection(",
         BAR + """    painter->setBrush( item.color );
    painter->drawRoundedRect( rect_, radius, radius );""")

edit("gui/ChoicePage.h",
     ("    void orkaDescribe();\n",
      "    void orkaDescribe();\n    void orkaPickPartition();\n    QString orkaName( Partition* part );\n"
      "    QString m_splitPath;  // ostatnio dzielona partycja i jej rozmiar, żeby \"Wstecz\" ich nie gubił\n"
      "    qint64 m_splitSize = -1;\n    qint64 m_splitUsed = 0;\n    bool m_splitSingle = false;\n"))
edit("gui/ChoicePage.cpp",
     ("#include <QtConcurrent/QtConcurrent>\n", "#include <QtConcurrent/QtConcurrent>\n\n#include <functional>\n#include <limits>\n"),
     ("    auto priorSelection = m_beforePartitionBarsView->selectionModel()->currentIndex();\n",
      "    auto priorSelection = m_beforePartitionBarsView->selectionModel()->currentIndex();\n"
      "    // cofanie zmian działa w osobnym wątku i do jego końca nie wolno zaglądać do partycji\n"
      "    const bool reverting = m_core->isDirty();\n"),
     ("                    // not a true view.\n"
      "                    updateActionChoicePreview( m_config->installChoice() );\n",
      "                    // not a true view.\n"
      "                    updateActionChoicePreview( m_config->installChoice() );\n"
      "                    orkaPickPartition();\n"),
     ("    updateNextEnabled();\n    updateActionChoicePreview( choice );\n}\n",
      "    updateNextEnabled();\n    updateActionChoicePreview( choice );\n"
      "    if ( !reverting )\n    {\n        orkaPickPartition();\n    }\n}\n"
      """
void
ChoicePage::orkaPickPartition()
{
    if ( m_config->installChoice() != InstallChoice::Alongside || !m_beforePartitionBarsView )
    {
        return;
    }

    const auto* model = m_beforePartitionBarsView->model();
    QModelIndex best;
    qint64 bestSize = 0;
    int count = 0;
    const std::function< void( const QModelIndex& ) > look = [ & ]( const QModelIndex& parent )
    {
        for ( int row = 0; row < model->rowCount( parent ); ++row )
        {
            const QModelIndex index = model->index( row, 0, parent );
            auto* part = static_cast< Partition* >( index.data( PartitionModel::PartitionPtrRole ).value< void* >() );
            if ( PartUtils::canBeResized( part, Logger::Once() ) )
            {
                ++count;
                // ta wybrana wcześniej, a jak jej nie ma, to największa
                const qint64 size = part->partitionPath() == m_splitPath ? std::numeric_limits< qint64 >::max()
                                                                         : part->capacity();
                if ( size > bestSize )
                {
                    best = index;
                    bestSize = size;
                }
            }
            look( index );
        }
    };
    look( QModelIndex() );
    if ( !best.isValid() )
    {
        return;
    }

    m_splitSingle = count == 1;
    m_previewBeforeFrame->setVisible( !m_splitSingle );
    m_previewBeforeLabel->setVisible( !m_splitSingle );
    const QStringList texts = OrkaWindows::alongsideTexts();
    m_selectLabel->setText( "<strong>" + texts[ 0 ] + "</strong>" + ( m_splitSingle ? QString() : "<br/>" + texts[ 1 ] ) );
    m_beforePartitionBarsView->selectionModel()->setCurrentIndex( best, QItemSelectionModel::ClearAndSelect );
}

QString
ChoicePage::orkaName( Partition* part )
{
    if ( m_splitSingle && part->fileSystem().type() == FileSystem::Ntfs )
    {
        for ( const auto& entry : getOsproberEntriesForDevice( selectedDevice() ) )
        {
            if ( entry.prettyName.contains( "Windows" ) )
            {
                return "Windows";
            }
        }
    }
    const QString label = part->fileSystem().label();
    return label.isEmpty() ? part->partitionPath() : label;
}
"""),
     ("    m_afterPartitionSplitterWidget->setSplitPartition( part->partitionPath(),\n"
      "                                                       qRound64( part->used() * 1.1 ),\n"
      "                                                       part->capacity() - requiredStorageB,\n"
      "                                                       part->capacity() / 2 );\n",
      "    const qint64 most = part->capacity() - requiredStorageB;\n"
      "    const qint64 least = qMin( qRound64( part->used() * 1.1 ), most );\n"
      "    const bool again = part->partitionPath() == m_splitPath && m_splitSize > 0;\n"
      "    const qint64 wanted = again ? m_splitSize : part->used() + ( part->capacity() - part->used() ) / 2;\n"
      "    m_splitPath = part->partitionPath();\n"
      "    m_splitUsed = part->used();\n"
      "    m_afterPartitionSplitterWidget->setNames( orkaName( part ), Calamares::Branding::instance()->shortProductName() );\n"
      "    m_afterPartitionSplitterWidget->setSplitPartition(\n"
      "        part->partitionPath(), least, most, qBound( least, wanted, most ) );\n"),
     ("    m_reuseHomeCheckBox->hide();\n    Calamares::JobQueue::instance()->globalStorage()->insert( \"reuseHome\", false );\n",
      "    m_reuseHomeCheckBox->hide();\n    Calamares::JobQueue::instance()->globalStorage()->insert( \"reuseHome\", false );\n"
      "    m_previewBeforeFrame->show();\n    m_previewBeforeLabel->show();\n"),
     ("        m_selectLabel->setText( tr( \"<strong>Select a partition to shrink, \"\n"
      "                                    \"then drag the bottom bar to resize</strong>\" ) );\n", ""),
     ("                     Q_UNUSED( path )\n                     sizeLabel->setText(\n"
      "                         tr( \"%1 will be shrunk to %2MiB and a new \"\n"
      "                             \"%3MiB partition will be created for %4.\",\n"
      "                             \"@info, %1 is partition name, %4 is product name\" )\n"
      "                             .arg( m_beforePartitionBarsView->selectionModel()->currentIndex().data().toString() )\n"
      "                             .arg( Calamares::BytesToMiB( size ) )\n"
      "                             .arg( Calamares::BytesToMiB( sizeNext ) )\n"
      "                             .arg( Calamares::Branding::instance()->shortProductName() ) );\n",
      "                     Q_UNUSED( path )\n                     m_splitSize = size;\n"
      "                     sizeLabel->setText( OrkaWindows::alongsideTexts().value( 2 ).arg(\n"
      "                         m_afterPartitionSplitterWidget->name(),\n"
      "                         OrkaWindows::gigabytes( size ),\n"
      "                         OrkaWindows::gigabytes( size - m_splitUsed ),\n"
      "                         OrkaWindows::gigabytes( sizeNext ) ) );\n"),
     ("        m_efiLabel->setText( tr( \"The EFI system partition at %1 will be used for \"\n"
      "                                 \"starting %2.\",\n"
      "                                 \"@info, %1 is partition path, %2 is product name\" )\n"
      "                                 .arg( efiSystemPartitions.first()->partitionPath() )\n"
      "                                 .arg( Calamares::Branding::instance()->shortProductName() ) );\n",
      "        m_efiLabel->hide();\n"))

edit("gui/PartitionSplitterWidget.h",
     ("    qint64 splitPartitionSize() const;\n",
      "    /// Nazwy na pasku: zmniejszana partycja i nowy system\n"
      "    void setNames( const QString& current, const QString& next );\n    QString name() const { return m_name; }\n\n"
      "    qint64 splitPartitionSize() const;\n"),
     ("    QString m_itemToResizePath;\n", "    QString m_itemToResizePath;\n    QString m_name;\n    QString m_nextName;\n"))
edit("gui/PartitionSplitterWidget.cpp",
     ('#include "core/KPMHelpers.h"\n', '#include "core/KPMHelpers.h"\n#include "core/OrkaWindows.h"\n'),
     ("static const int VIEW_HEIGHT = qMax( Calamares::defaultFontHeight() + 8,  // wins out with big fonts\n"
      "                                     int( Calamares::defaultFontHeight() * 0.6 ) + 22 );  // wins out with small fonts\n",
      "static const int VIEW_HEIGHT = qMax( Calamares::defaultFontHeight() + 20, 38 );\nstatic constexpr int KNOB = 13;\n"),
     ("    , HANDLE_SNAP( QApplication::startDragDistance() )\n", "    , HANDLE_SNAP( 2 * KNOB )\n"),
     ("qint64\nPartitionSplitterWidget::splitPartitionSize() const\n",
      "void\nPartitionSplitterWidget::setNames( const QString& current, const QString& next )\n{\n"
      "    m_name = current;\n    m_nextName = next;\n}\n\n"
      "qint64\nPartitionSplitterWidget::splitPartitionSize() const\n"))
path = MOD / "gui/PartitionSplitterWidget.cpp"
text = path.read_text(encoding="utf-8")
old = "    painter->setBrush( item.color );\n    painter->drawRoundedRect( rect_, radius, radius );\n}"
if text.count(old) != 1:
    sys.exit("PartitionSplitterWidget.cpp: brak końca drawSection")
path.write_text(text.replace(old, old[:-1] + """
    const bool next = item.status == PartitionSplitterItem::ResizingNext;
    if ( !next && item.status != PartitionSplitterItem::Resizing )
    {
        return;
    }
    // nazwa i rozmiar, a jak się nie mieszczą obok kółka, to sam rozmiar
    const QString size = OrkaWindows::gigabytes( item.size );
    const QString full = ( next ? m_nextName : m_name ) + "  " + size;
    QFont font = painter->font();
    font.setBold( true );
    painter->setFont( font );
    const QRect room( x + KNOB + 4, rect_.y(), width - 2 * KNOB - 8, rect_.height() );
    const QFontMetrics fm( font );
    const QString text = fm.horizontalAdvance( full ) <= room.width() ? full : size;
    if ( fm.horizontalAdvance( text ) <= room.width() )
    {
        painter->setPen( next ? QColor( Qt::white ) : QColor( "#15172b" ) );
        painter->drawText( room, Qt::AlignCenter, text );
    }
}"""), encoding="utf-8")
function("gui/PartitionSplitterWidget.cpp", "PartitionSplitterWidget::drawResizeHandle(", """
    if ( !m_itemToResize )
    {
        return;
    }

    // kółko ze strzałkami w te strony, w które da się jeszcze przesunąć
    const QPointF c( x, rect_.center().y() + 0.5 );
    painter->setClipRect( rect_ );
    painter->setRenderHint( QPainter::Antialiasing, true );
    painter->setPen( QPen( QColor( "#15172b" ), 2 ) );
    painter->setBrush( Qt::white );
    painter->drawEllipse( c, KNOB, KNOB );
    painter->setPen( Qt::NoPen );
    painter->setBrush( QColor( "#15172b" ) );
    for ( const int side : { -1, 1 } )
    {
        if ( side < 0 ? m_itemToResize.size > m_itemMinSize : m_itemToResize.size < m_itemMaxSize )
        {
            const QPointF arrow[ 3 ]
                = { c + QPointF( side * 9, 0 ), c + QPointF( side * 3, -5 ), c + QPointF( side * 3, 5 ) };
            painter->drawPolygon( arrow, 3 );
        }
    }""")

function("gui/PartitionLabelsView.cpp", "\ndrawPartitionSquare(", """
    painter->setRenderHint( QPainter::Antialiasing, true );
    painter->setPen( Qt::NoPen );
    painter->setBrush( brush );
    painter->drawRoundedRect( rect.adjusted( 0, 0, -1, -1 ), 4, 4 );""")
function("gui/PartitionLabelsView.cpp", "\ndrawSelectionSquare(", """
    Q_UNUSED( brush )
    painter->save();
    painter->setPen( Qt::NoPen );
    painter->setBrush( Qt::white );
    painter->drawEllipse( rect.adjusted( 1, 1, -2, -2 ) );
    painter->restore();""")
edit("gui/PartitionLabelsView.cpp",
     ("static const int CORNER_RADIUS = 2;\n", "static const int CORNER_RADIUS = 6;\nstatic const int TEXT_GAP = 8;\n"),
     ("            painter->setBrush( QPalette().window().color().lighter( 102 ) );\n",
      "            QColor hover = palette().color( QPalette::Text );\n            hover.setAlpha( 28 );\n"
      "            painter->setBrush( hover );\n"))
function("gui/PartitionLabelsView.cpp", "PartitionLabelsView::sizeForLabel(", """
    int height = 0;
    int width = LABEL_PARTITION_SQUARE_MARGIN + TEXT_GAP * ( text.count() - 1 );
    for ( const QString& textLine : text )
    {
        const QSize textSize = fontMetrics().size( Qt::TextSingleLine, textLine );
        height = qMax( height, textSize.height() );
        width += textSize.width();
    }
    return QSize( width, height + 2 );""")
function("gui/PartitionLabelsView.cpp", "PartitionLabelsView::drawLabel(", """
    const QFontMetrics fm = painter->fontMetrics();
    const int side = LABEL_PARTITION_SQUARE_MARGIN - 5;
    int x = pos.x() + LABEL_PARTITION_SQUARE_MARGIN;
    QColor textColor = palette().color( QPalette::Text );
    for ( const QString& textLine : text )
    {
        painter->setPen( textColor );
        painter->drawText( x, pos.y() + fm.ascent(), textLine );
        x += fm.size( Qt::TextSingleLine, textLine ).width() + TEXT_GAP;
        textColor.setAlpha( 160 );
    }

    const QRect square( pos.x(), pos.y() + ( fm.height() - side ) / 2, side, side );
    drawPartitionSquare( painter, square, color );
    if ( selected )
    {
        drawSelectionSquare( painter, square.adjusted( 2, 2, -2, -2 ), color );
    }""")
print("Zmiany nałożone")

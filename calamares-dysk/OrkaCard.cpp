/* OrkaLinux: karta wyboru w kroku Dysk.
   SPDX-License-Identifier: GPL-3.0-or-later */
#include "gui/OrkaCard.h"

#include <QButtonGroup>
#include <QComboBox>
#include <QEvent>
#include <QGridLayout>
#include <QLabel>
#include <QMouseEvent>
#include <QRadioButton>
#include <QRegularExpression>
#include <QStyle>
#include <QTimer>

OrkaCard::OrkaCard( QWidget* parent )
    : QFrame( parent )
    , m_radio( new QRadioButton )
    , m_title( new QLabel )
    , m_text( new QLabel )
{
    setAttribute( Qt::WA_Hover );
    setCursor( Qt::PointingHandCursor );
    setSizePolicy( QSizePolicy::Expanding, QSizePolicy::Preferred );

    m_title->setObjectName( "orkaCardTitle" );
    m_text->setObjectName( "orkaCardText" );
    for ( QLabel* label : { m_title, m_text } )
    {
        label->setWordWrap( true );
        label->setAttribute( Qt::WA_TransparentForMouseEvents );
    }

    auto* grid = new QGridLayout( this );
    grid->setContentsMargins( 16, 8, 16, 8 );
    grid->setHorizontalSpacing( 10 );
    grid->setVerticalSpacing( 1 );
    grid->addWidget( m_radio, 0, 0 );
    grid->addWidget( m_title, 0, 1 );
    grid->addWidget( m_text, 1, 1 );
    grid->setColumnStretch( 1, 1 );
    grid->setRowStretch( 2, 1 );

    connect( m_radio, &QRadioButton::toggled, this, &OrkaCard::showState );
    showState( false );
}

void
OrkaCard::setText( const QString& text )
{
    static const QRegularExpression br( "<br ?/?>" );
    QString title = text.section( br, 0, 0 );
    QString rest = text.section( br, 1 );
    title.remove( QRegularExpression( "</?strong>" ) );
    rest.replace( "\"red\"", "\"#f0506a\"" );
    m_title->setText( title );
    m_text->setText( rest );
    m_radio->setAccessibleName( title );
}

void
OrkaCard::setChecked( bool checked )
{
    m_radio->setChecked( checked );
}

bool
OrkaCard::isChecked() const
{
    return m_radio->isChecked();
}

void
OrkaCard::addToGroup( QButtonGroup* group, int id )
{
    group->addButton( m_radio, id );
}

void
OrkaCard::addOptionsComboBox( QComboBox* box )
{
    m_boxes.append( box );
    box->setVisible( isChecked() );
}

void
OrkaCard::mouseReleaseEvent( QMouseEvent* event )
{
    if ( event->button() == Qt::LeftButton && rect().contains( event->pos() ) )
    {
        m_radio->click();
    }
}

void
OrkaCard::showState( bool checked )
{
    for ( QComboBox* box : m_boxes )
    {
        box->setVisible( checked );
    }
    setProperty( "selected", checked );
    style()->unpolish( this );
    style()->polish( this );
}

OrkaCardGrid::OrkaCardGrid( QWidget* parent )
    : QWidget( parent )
    , m_grid( new QGridLayout( this ) )
{
    m_grid->setContentsMargins( 0, 0, 0, 0 );
    m_grid->setSpacing( 8 );
    m_grid->setColumnStretch( 0, 1 );
    m_grid->setColumnStretch( 1, 1 );
}

void
OrkaCardGrid::addWidget( OrkaCard* card )
{
    m_cards.append( card );
    card->setParent( this );
    card->show();
    card->installEventFilter( this );
    arrange();
}

bool
OrkaCardGrid::eventFilter( QObject* object, QEvent* event )
{
    if ( event->type() == QEvent::ShowToParent || event->type() == QEvent::HideToParent )
    {
        QTimer::singleShot( 0, this, &OrkaCardGrid::arrange );
    }
    return QWidget::eventFilter( object, event );
}

void
OrkaCardGrid::arrange()
{
    int place = 0;
    for ( OrkaCard* card : m_cards )
    {
        m_grid->removeWidget( card );
        if ( !card->isHidden() )
        {
            m_grid->addWidget( card, place / 2, place % 2 );
            ++place;
        }
    }
}

/* OrkaLinux: karta wyboru w kroku Dysk (kółko, tytuł, opis) i siatka kart.
   Zastępuje PrettyRadioButton z Calamaresa, ma te same funkcje.
   SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef ORKACARD_H
#define ORKACARD_H

#include <QFrame>
#include <QList>

class QButtonGroup;
class QComboBox;
class QGridLayout;
class QLabel;
class QRadioButton;

class OrkaCard : public QFrame
{
    Q_OBJECT
public:
    explicit OrkaCard( QWidget* parent = nullptr );

    void setText( const QString& text );
    void setChecked( bool checked );
    bool isChecked() const;
    void addToGroup( QButtonGroup* group, int id );
    void addOptionsComboBox( QComboBox* box );

protected:
    void mouseReleaseEvent( QMouseEvent* event ) override;

private:
    void showState( bool checked );

    QRadioButton* m_radio;
    QLabel* m_title;
    QLabel* m_text;
    QList< QComboBox* > m_boxes;
};

class OrkaCardGrid : public QWidget
{
    Q_OBJECT
public:
    explicit OrkaCardGrid( QWidget* parent = nullptr );
    void addWidget( OrkaCard* card );

protected:
    bool eventFilter( QObject* object, QEvent* event ) override;

private:
    void arrange();

    QGridLayout* m_grid;
    QList< OrkaCard* > m_cards;
};

#endif

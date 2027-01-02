import QtQuick 2.15
import QtQuick.Layouts 1.3

OrkaPage {
    id: page
    texts: ({
        "en": ["Your account", "It stays on this computer. No registration, no email.", "Your name", "Login", "Computer name", "Password", "Repeat password",
               "Log in without a password", "The desktop opens right after the computer starts. You still need the password for installing apps.", "The passwords are different", "What should we call you?"],
        "pl": ["Twoje konto", "Zostaje na tym komputerze. Bez rejestracji i bez maila.", "Twoje imię", "Login", "Nazwa komputera", "Hasło", "Powtórz hasło",
               "Logowanie bez hasła", "Pulpit otworzy się od razu po starcie. Hasło i tak przyda się przy instalowaniu programów.", "Hasła się różnią", "Jak się do ciebie zwracać?"],
        "de": ["Dein Konto", "Es bleibt auf diesem Computer. Ohne Registrierung und ohne E-Mail.", "Dein Name", "Anmeldename", "Computername", "Passwort", "Passwort wiederholen",
               "Ohne Passwort anmelden", "Der Desktop öffnet sich direkt nach dem Start. Für neue Programme brauchst du das Passwort trotzdem.", "Die Passwörter sind verschieden", "Wie sollen wir dich nennen?"],
        "fr": ["Ton compte", "Il reste sur cet ordinateur. Sans inscription et sans e-mail.", "Ton nom", "Identifiant", "Nom de l'ordinateur", "Mot de passe", "Répète le mot de passe",
               "Ouvrir la session sans mot de passe", "Le bureau s'ouvre dès le démarrage. Le mot de passe reste nécessaire pour installer des applis.", "Les mots de passe sont différents", "Comment t'appeler ?"],
        "es": ["Tu cuenta", "Se queda en este ordenador. Sin registro y sin correo.", "Tu nombre", "Usuario", "Nombre del ordenador", "Contraseña", "Repite la contraseña",
               "Entrar sin contraseña", "El escritorio se abre nada más arrancar. La contraseña sigue haciendo falta para instalar programas.", "Las contraseñas son distintas", "¿Cómo te llamamos?"],
        "it": ["Il tuo account", "Resta su questo computer. Senza registrazione e senza email.", "Il tuo nome", "Nome utente", "Nome del computer", "Password", "Ripeti la password",
               "Accedi senza password", "Il desktop si apre subito dopo l'avvio. La password serve comunque per installare programmi.", "Le password sono diverse", "Come ti chiamiamo?"],
        "pt": ["Sua conta", "Ela fica neste computador. Sem cadastro e sem e-mail.", "Seu nome", "Login", "Nome do computador", "Senha", "Repita a senha",
               "Entrar sem senha", "A área de trabalho abre logo ao iniciar. A senha ainda é necessária para instalar programas.", "As senhas são diferentes", "Como podemos chamar você?"],
        "uk": ["Ваш обліковий запис", "Він лишається на цьому комп'ютері. Без реєстрації й без пошти.", "Ваше ім'я", "Логін", "Назва комп'ютера", "Пароль", "Повторіть пароль",
               "Входити без пароля", "Робочий стіл відкриється одразу після запуску. Пароль усе одно потрібен, щоб встановлювати програми.", "Паролі різняться", "Як до вас звертатися?"]
    })

    Component.onCompleted: fullName.input.forceActiveFocus()

    ColumnLayout {
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width, 680)
        spacing: 14

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: form.implicitHeight + 36
            radius: 16
            color: page.cardColor
            border.width: 1
            border.color: page.cardBorder

            GridLayout {
                id: form
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 18
                columns: 2
                columnSpacing: 18
                rowSpacing: 14

                OrkaField {
                    id: fullName
                    Layout.fillWidth: true
                    Layout.columnSpan: 2
                    label: page.tr[2]
                    hint: page.tr[10]
                    value: config.fullName
                    onTyped: (text) => config.setFullName(text)
                    input.KeyNavigation.tab: login.input
                }
                OrkaField {
                    id: login
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    Layout.alignment: Qt.AlignTop
                    label: page.tr[3]
                    value: config.loginName
                    problem: text !== "" ? config.loginNameStatus : ""
                    onTyped: (text) => config.setLoginName(text)
                    input.KeyNavigation.tab: host.input
                }
                OrkaField {
                    id: host
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    Layout.alignment: Qt.AlignTop
                    label: page.tr[4]
                    value: config.hostname
                    problem: text !== "" ? config.hostnameStatus : ""
                    onTyped: (text) => config.setHostName(text)
                    input.KeyNavigation.tab: pass.input
                }
                OrkaField {
                    id: pass
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    Layout.alignment: Qt.AlignTop
                    label: page.tr[5]
                    secret: true
                    value: config.userPassword
                    onTyped: (text) => config.setUserPassword(text)
                    input.KeyNavigation.tab: again.input
                }
                OrkaField {
                    id: again
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    Layout.alignment: Qt.AlignTop
                    label: page.tr[6]
                    secret: true
                    value: config.userPasswordSecondary
                    problem: text !== "" && text !== pass.text ? page.tr[9] : ""
                    onTyped: (text) => config.setUserPasswordSecondary(text)
                }
            }
        }

        Rectangle {
            id: auto
            Layout.fillWidth: true
            Layout.preferredHeight: autoText.implicitHeight + 28
            radius: 16
            color: page.cardColor
            border.width: 1
            border.color: autoMouse.containsMouse || activeFocus ? page.accent : page.cardBorder
            activeFocusOnTab: true
            function flip() { config.setAutoLogin(!config.doAutoLogin); }
            Keys.onSpacePressed: flip()

            ColumnLayout {
                id: autoText
                anchors.left: parent.left
                anchors.right: knob.left
                anchors.leftMargin: 18
                anchors.rightMargin: 18
                anchors.verticalCenter: parent.verticalCenter
                spacing: 2
                Text {
                    Layout.fillWidth: true
                    text: page.tr[7]
                    color: page.textColor
                    font.pointSize: 10.5
                    font.bold: true
                    wrapMode: Text.WordWrap
                }
                Text {
                    Layout.fillWidth: true
                    text: page.tr[8]
                    color: page.mutedColor
                    font.pointSize: 9.5
                    wrapMode: Text.WordWrap
                }
            }
            OrkaSwitch {
                id: knob
                anchors.right: parent.right
                anchors.rightMargin: 18
                anchors.verticalCenter: parent.verticalCenter
                on: config.doAutoLogin
            }
            MouseArea {
                id: autoMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: auto.flip()
            }
        }
    }
}

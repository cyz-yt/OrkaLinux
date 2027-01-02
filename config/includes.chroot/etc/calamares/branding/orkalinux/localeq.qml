import QtQuick 2.15
import QtQuick.Layouts 1.3

OrkaPage {
    id: page
    texts: ({
        "en": ["Where are you?", "Click your city on the map or pick it from the list.", "Region", "City", "System language", "Numbers and dates", "Time zone: %1"],
        "pl": ["Gdzie jesteś?", "Kliknij swoje miasto na mapie albo wybierz je z listy.", "Region", "Miasto", "Język systemu", "Liczby i daty", "Strefa czasowa: %1"],
        "de": ["Wo bist du?", "Klick deine Stadt auf der Karte an oder wähle sie aus der Liste.", "Region", "Stadt", "Systemsprache", "Zahlen und Datum", "Zeitzone: %1"],
        "fr": ["Où es-tu ?", "Clique sur ta ville sur la carte ou choisis-la dans la liste.", "Région", "Ville", "Langue du système", "Nombres et dates", "Fuseau horaire : %1"],
        "es": ["¿Dónde estás?", "Pulsa tu ciudad en el mapa o elígela en la lista.", "Región", "Ciudad", "Idioma del sistema", "Números y fechas", "Zona horaria: %1"],
        "it": ["Dove ti trovi?", "Fai clic sulla tua città nella mappa o sceglila dall'elenco.", "Regione", "Città", "Lingua del sistema", "Numeri e date", "Fuso orario: %1"],
        "pt": ["Onde você está?", "Clique na sua cidade no mapa ou escolha na lista.", "Região", "Cidade", "Idioma do sistema", "Números e datas", "Fuso horário: %1"],
        "uk": ["Де ви?", "Натисніть своє місто на мапі або виберіть його зі списку.", "Регіон", "Місто", "Мова системи", "Числа й дати", "Часовий пояс: %1"]
    })

    readonly property string zone: config.currentTimezoneCode || ""
    readonly property string zoneRegion: zone.split("/")[0]
    readonly property string zoneCity: zone.substring(zoneRegion.length + 1)
    onZoneChanged: Qt.callLater(syncZone)
    Component.onCompleted: { loadCities(); syncZone(); }

    readonly property string languageCode: { config.currentLanguageStatus; return config.currentLanguageCode || ""; }
    readonly property string lcCode: { config.currentLCStatus; return config.currentLCCode || ""; }
    readonly property var locales: {
        var out = [], list = config.supportedLocales;
        for (var i = 0; i < list.length; i++) {
            var code = String(list[i]), name = code.split(/[. @]/)[0], l = Qt.locale(name);
            var known = l.name === name && l.nativeLanguageName;
            var label = known ? l.nativeLanguageName + " (" + l.nativeTerritoryName + ")" : code;
            if (known && code.indexOf("@") >= 0)
                label += " – " + code;
            out.push({ label: label, code: code });
        }
        return out.sort(function(x, y) { return x.label.localeCompare(y.label); });
    }
    function localeIndex(code) {
        var want = String(code || "").split(/[. ]/)[0], close = -1;
        for (var i = 0; i < locales.length; i++) {
            if (locales[i].code === code)
                return i;
            if (close < 0 && locales[i].code.split(/[. ]/)[0] === want)
                close = i;
        }
        return close;
    }

    function syncZone() {
        if (!zone)
            return;
        if (config.regionalZonesModel.region !== zoneRegion)
            config.regionalZonesModel.region = zoneRegion;
        region.current = region.indexOfValue(zoneRegion);
        city.current = city.indexOfValue(zoneCity);
        map.requestPaint();
    }

    property var cities: []
    function loadCities() {
        var x = new XMLHttpRequest();
        x.onreadystatechange = function() {
            if (x.readyState !== XMLHttpRequest.DONE)
                return;
            var out = [];
            var lines = (x.responseText || "").split("\n");
            for (var i = 0; i < lines.length; i++) {
                var m = /^[A-Z]{2}\t([+-])(\d\d)(\d\d)(?:\d\d)?([+-])(\d{3})(\d\d)(?:\d\d)?\t(\S+)/.exec(lines[i]);
                if (!m)
                    continue;
                var lat = (parseInt(m[2], 10) + parseInt(m[3], 10) / 60) * (m[1] === "-" ? -1 : 1);
                var lon = (parseInt(m[5], 10) + parseInt(m[6], 10) / 60) * (m[4] === "-" ? -1 : 1);
                out.push({ zone: m[7], x: mapX(lon), y: mapY(lat) });
            }
            page.cities = out;
            map.requestPaint();
        };
        x.open("GET", "file:///usr/share/zoneinfo/zone.tab");
        x.send();
    }
    readonly property var latPoints: [[80, 18], [76.5, 37], [71.1, 58], [58.6, 95], [50, 115], [37.2, 146.5],
                                      [31.4, 158], [-8.7, 233], [-34.8, 283.5], [-55.9, 331], [-60, 341]]
    function mapX(lon) { return ((364 + lon * 780 / 360 + 780) % 780) / 780; }
    function mapY(lat) {
        var p = latPoints;
        for (var i = 1; i < p.length - 1 && lat < p[i][0]; i++) {}
        var y = p[i - 1][1] + (p[i][1] - p[i - 1][1]) * (p[i - 1][0] - lat) / (p[i - 1][0] - p[i][0]);
        return (y - 13) / 325;
    }

    readonly property var land: [
        "0000003fefff200000000000000000", "000000efbfffc00000000180000000", "0000007e7fff800e00000020000000",
        "0000801c7fff800000000020000000", "0000387807ff8000001803fc020000", "0001808803ff800000201ffe000000",
        "000179be01ff800000217fffe3c000", "3f843ccb81ff0001e0017ffffffc60", "7ffffff8c1f80007fcff7ffffffff8",
        "7ffeffe1e1e0600ff3fffffffffff6", "3fffffc0c1c0001efffffffffffff0", "7fffff8300c0003dfffffffffff3c0",
        "183fff83a000002cfffffffffe0400", "000fffe3f0000209fffffffffc0c00", "0007fffbf800051ffffffffffe0800",
        "0003fffff800017ffffffffffe0000", "0001ffffc40001fffffffffffe0000", "0001ffe7e00000ffd73ffffffc0000",
        "0001ffff8000078b833ffffff10000", "0001fffe000007017fbfffff600000", "0001fffe000002203fbfffff220000",
        "00007ffc000003f00fffffff000000", "00003ff8000007ffffffffff800000", "00001f0000000fffefbfffff000000",
        "00000f0000001ffff7e1fffe000000", "0000072000001ffff7f0f9f0000000", "000001e000001ffffbc070f0000000",
        "0000003000001fffff006078000000", "00000001c0001fffff806010000000", "00000003f8000fffff800000000000",
        "00000003fe00001fff0000a2000000", "00000007fe00001ffc000066000000", "00000007ffe0000ff8000020070000",
        "00000007fff0000ff8000000038000", "00000003fff00007fc000000000000", "00000001ffe0000ffc800000190000",
        "00000000ffe0000ff98000007f8000", "000000007fe00007f1000001ffc000", "000000007f800007f1000003ffe000",
        "00000000ff000007e0000003ffe000", "00000000fe000003c0000001ffe000", "00000000fc0000038000000103e000",
        "00000000f80000000000000001c000", "00000000e000000000000000000020", "00000000c000000000000000000040",
        "00000000c000000000000000000080", "00000001c000000000000000000000", "000000008000000000000000000000",
        "000000000000000000000000000000", "000000000000000000000000000000"
    ]

    RowLayout {
        anchors.fill: parent
        spacing: 24

        Rectangle {
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignTop
            Layout.preferredHeight: map.height + 32 + 26
            radius: 16
            color: page.cardColor
            border.width: 1
            border.color: page.cardBorder

            Canvas {
                id: map
                x: 16
                y: 16
                width: parent.width - 32
                height: width * 325 / 780

                property int hover: -1
                function nearest(mx, my) {
                    var best = -1, dist = 1e9;
                    for (var i = 0; i < page.cities.length; i++) {
                        var dx = page.cities[i].x * width - mx, dy = page.cities[i].y * height - my;
                        if (dx * dx + dy * dy < dist) {
                            dist = dx * dx + dy * dy;
                            best = i;
                        }
                    }
                    return best;
                }
                onHoverChanged: requestPaint()
                onWidthChanged: requestPaint()
                onPaint: {
                    var c = getContext("2d");
                    c.reset();
                    var step = width / 120, r = step * 0.34;
                    c.fillStyle = "#5a6088";
                    for (var y = 0; y < page.land.length; y++)
                        for (var x = 0; x < 30; x++) {
                            var bits = parseInt(page.land[y][x], 16);
                            for (var b = 0; b < 4; b++)
                                if (bits & (8 >> b)) {
                                    c.beginPath();
                                    c.arc((4 * x + b + 0.5) * step, (y + 0.5) * step, r, 0, 2 * Math.PI);
                                    c.fill();
                                }
                        }
                    for (var i = 0; i < page.cities.length; i++) {
                        var p = page.cities[i], here = p.zone === page.zone;
                        if (!here && i !== hover)
                            continue;
                        var px = p.x * width, py = p.y * height;
                        if (here) {
                            c.fillStyle = Qt.rgba(page.accent.r, page.accent.g, page.accent.b, 0.3);
                            c.beginPath();
                            c.arc(px, py, 11, 0, 2 * Math.PI);
                            c.fill();
                        }
                        c.fillStyle = here ? page.accent : page.textColor;
                        c.beginPath();
                        c.arc(px, py, here ? 5 : 3.5, 0, 2 * Math.PI);
                        c.fill();
                    }
                }
                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onPositionChanged: (mouse) => map.hover = map.nearest(mouse.x, mouse.y)
                    onExited: map.hover = -1
                    onClicked: (mouse) => {
                        var i = map.nearest(mouse.x, mouse.y);
                        if (i < 0)
                            return;
                        var z = page.cities[i].zone, r = z.split("/")[0];
                        config.setCurrentLocation(r, z.substring(r.length + 1));
                    }
                }
            }
            Text {
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 13
                x: 16
                width: parent.width - 32
                horizontalAlignment: Text.AlignHCenter
                text: map.hover >= 0 ? page.cities[map.hover].zone.replace(/_/g, " ")
                                     : page.tr[6].arg(page.zone.replace(/_/g, " "))
                color: page.mutedColor
                font.pointSize: 10
                elide: Text.ElideRight
            }
        }

        ColumnLayout {
            Layout.preferredWidth: 300
            Layout.maximumWidth: 300
            Layout.alignment: Qt.AlignTop
            spacing: 14

            OrkaCombo {
                id: region
                Layout.fillWidth: true
                label: page.tr[2]
                textRole: "name"
                valueRole: "key"
                model: config.regionModel
                onCountChanged: Qt.callLater(page.syncZone)
                onPicked: (index) => {
                    var r = valueAt(index);
                    config.regionalZonesModel.region = r;
                    if (city.count > 0)
                        config.setCurrentLocation(r, city.valueAt(0));
                }
            }
            OrkaCombo {
                id: city
                Layout.fillWidth: true
                label: page.tr[3]
                textRole: "name"
                valueRole: "key"
                model: config.regionalZonesModel
                onCountChanged: Qt.callLater(page.syncZone)
                onPicked: (index) => config.setCurrentLocation(page.zoneRegion, valueAt(index))
            }
            OrkaCombo {
                Layout.fillWidth: true
                label: page.tr[4]
                textRole: "label"
                model: page.locales
                current: page.localeIndex(page.languageCode)
                fallback: page.languageCode
                onPicked: (index) => config.currentLanguageCode = page.locales[index].code
            }
            OrkaCombo {
                Layout.fillWidth: true
                label: page.tr[5]
                textRole: "label"
                model: page.locales
                current: page.localeIndex(page.lcCode)
                fallback: page.lcCode
                onPicked: (index) => config.currentLCCode = page.locales[index].code
            }
        }
    }
}

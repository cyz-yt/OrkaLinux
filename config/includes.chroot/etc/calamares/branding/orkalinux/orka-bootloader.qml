OrkaChoice {
    standard: "grub"
    items: [
        { id: "grub", image: "bootloader-grub.png" },
        { id: "systemd-boot", image: "bootloader-systemd-boot.png" }
    ]
    texts: ({
        "en": ["What should start the system?", "If you're not sure, leave GRUB.",
               "GRUB (recommended)", "Works on every PC, also with Secure Boot and on older computers (BIOS).",
               "systemd-boot", "Simpler and faster to start. UEFI only, with Secure Boot turned off. You still get GRUB on BIOS computers and when the EFI partition is small, as it usually is next to Windows."],
        "pl": ["Co ma uruchamiać system?", "Jak nie wiesz, zostaw GRUB-a.",
               "GRUB (polecany)", "Działa na każdym komputerze, także z Secure Boot i na starszych (BIOS).",
               "systemd-boot", "Prostszy i szybciej startuje. Tylko UEFI, z wyłączonym Secure Boot. Przy BIOS-ie i małej partycji EFI (zwykle obok Windowsa) i tak będzie GRUB."],
        "de": ["Womit soll das System starten?", "Im Zweifel bei GRUB bleiben.",
               "GRUB (empfohlen)", "Läuft auf jedem PC, auch mit Secure Boot und auf älteren Rechnern (BIOS).",
               "systemd-boot", "Einfacher und startet schneller. Nur UEFI, ohne Secure Boot. Bei BIOS und kleiner EFI-Partition (meist neben Windows) wird trotzdem GRUB genutzt."],
        "fr": ["Qu'est-ce qui lance le système ?", "Dans le doute, garde GRUB.",
               "GRUB (recommandé)", "Fonctionne sur tous les PC, aussi avec Secure Boot et sur les anciens (BIOS).",
               "systemd-boot", "Plus simple et plus rapide au démarrage. UEFI uniquement, sans Secure Boot. Avec un BIOS ou une petite partition EFI (souvent à côté de Windows), GRUB est utilisé."],
        "es": ["¿Qué debe arrancar el sistema?", "Si no lo tienes claro, deja GRUB.",
               "GRUB (recomendado)", "Funciona en cualquier ordenador, también con Secure Boot y en los antiguos (BIOS).",
               "systemd-boot", "Más sencillo y arranca antes. Solo UEFI, con Secure Boot desactivado. Con BIOS o una partición EFI pequeña (lo normal junto a Windows) se usa GRUB."],
        "it": ["Che cosa deve avviare il sistema?", "Nel dubbio, lascia GRUB.",
               "GRUB (consigliato)", "Funziona su ogni PC, anche con Secure Boot e su quelli più vecchi (BIOS).",
               "systemd-boot", "Più semplice e più veloce. Solo UEFI, con Secure Boot disattivato. Con BIOS o una partizione EFI piccola (di solito accanto a Windows) si usa comunque GRUB."],
        "pt": ["O que deve iniciar o sistema?", "Na dúvida, deixe o GRUB.",
               "GRUB (recomendado)", "Funciona em qualquer PC, também com Secure Boot e nos mais antigos (BIOS).",
               "systemd-boot", "Mais simples e inicia mais rápido. Só UEFI, com Secure Boot desligado. Com BIOS ou partição EFI pequena (comum ao lado do Windows), o GRUB é usado."],
        "uk": ["Що має запускати систему?", "Якщо не певні, залиште GRUB.",
               "GRUB (рекомендовано)", "Працює на кожному комп'ютері, також із Secure Boot і на старіших (BIOS).",
               "systemd-boot", "Простіший і запускається швидше. Лише UEFI, з вимкненим Secure Boot. Із BIOS або малим розділом EFI (зазвичай поруч із Windows) усе одно буде GRUB."]
    })
}
